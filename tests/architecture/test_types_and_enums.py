import ast
import re
from collections import Counter
from pathlib import Path

from tests.architecture.source_index import (
    CLI_MODULE,
    CONFIG_MODULE,
    ENUMS_MODULE,
    REPO_ROOT,
    TYPES_MODULE,
    location,
    parse,
    source_files,
)

GENERIC_CONSTRAINED_ALIASES = {
    "NonNegativeInt",
    "PositiveInt",
    "SignedInt",
    "NonNegativeFloat",
    "PositiveFloat",
    "FiniteFloat",
    "UnitInterval",
    "OpenUnitInterval",
}
ENUM_BASES = {"Enum", "StrEnum", "IntEnum", "Flag"}
PRIMITIVE_ALIAS_NAMES = {"int", "float", "str", "bool", "Any", "object", "dict"}


def _semantic_alias_name(target: ast.expr) -> bool:
    return isinstance(target, ast.Name) and target.id[:1].isupper() and not target.id.isupper()


def _is_alias_target(node: ast.stmt) -> bool:
    if isinstance(node, ast.Assign):
        return (
            len(node.targets) == 1
            and _semantic_alias_name(node.targets[0])
            and isinstance(
                node.value,
                ast.Subscript | ast.BinOp | ast.Name | ast.Attribute | ast.Call,
            )
        )
    if isinstance(node, ast.AnnAssign):
        return _semantic_alias_name(node.target) and (
            (isinstance(node.annotation, ast.Name) and node.annotation.id == "TypeAlias")
            or (isinstance(node.annotation, ast.Attribute) and node.annotation.attr == "TypeAlias")
        )
    if isinstance(node, ast.TypeAlias):
        return _semantic_alias_name(node.name)
    return False


def _enum_classes(path: Path) -> list[ast.ClassDef]:
    return [
        node
        for node in ast.walk(parse(path))
        if isinstance(node, ast.ClassDef)
        and any(isinstance(base, ast.Name) and base.id in ENUM_BASES for base in node.bases)
    ]


def _members(enum: ast.ClassDef) -> dict[str, str]:
    return {
        item.targets[0].id: item.value.value
        for item in enum.body
        if isinstance(item, ast.Assign)
        and isinstance(item.targets[0], ast.Name)
        and isinstance(item.value, ast.Constant)
        and isinstance(item.value.value, str)
    }


def _primitive_aliases(tree: ast.Module) -> list[str]:
    definitions: dict[str, ast.expr] = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target, value = node.targets[0], node.value
        elif isinstance(node, ast.AnnAssign):
            target, value = node.target, node.value
        elif isinstance(node, ast.TypeAlias):
            target, value = node.name, node.value
        else:
            continue
        if (
            value is not None
            and isinstance(target, ast.Name)
            and target.id[:1].isupper()
            and not target.id.isupper()
        ):
            definitions[target.id] = value

    def primitive_names(expression: ast.expr, visited: frozenset[str] = frozenset()) -> set[str]:
        names = {
            candidate.id if isinstance(candidate, ast.Name) else candidate.attr
            for candidate in ast.walk(expression)
            if isinstance(candidate, ast.Name | ast.Attribute)
        }
        nested = {
            alias
            for alias in names & (definitions.keys() - visited)
            for alias in primitive_names(definitions[alias], visited | {alias})
        }
        return names | nested

    return [
        name
        for name, expression in definitions.items()
        if primitive_names(expression, frozenset({name})) & PRIMITIVE_ALIAS_NAMES
        and isinstance(expression, ast.Subscript | ast.BinOp | ast.Name | ast.Attribute | ast.Call)
    ]


def test_type_aliases_are_defined_only_in_types_py() -> None:
    offenders = [
        location(path, node.lineno)
        for path in source_files(TYPES_MODULE)
        for node in parse(path).body
        if _is_alias_target(node)
    ]
    assert not offenders, offenders


def test_primitive_alias_laundering_mutations_are_detected() -> None:
    snippets = (
        "PolicyLike = str\n",
        "ClientLike = int\n",
        "import builtins\nClientLike = builtins.int\n",
        "Payload = dict[str, Any]\n",
        "Payload = typing.Mapping[str, object]\n",
        'PolicyLike = NewType("PolicyLike", str)\n',
        "CountLike = typing.Annotated[int, Field(gt=0)]\n",
        "from typing import TypeAlias\nClientLike: TypeAlias = int\n",
        "type ClientLike = int\n",
        "Primitive = int\nClientLike = Primitive\n",
    )
    for snippet in snippets:
        assert _primitive_aliases(ast.parse(snippet))


def test_type_alias_laundering_scanner_detects_qualified_and_modern_aliases() -> None:
    snippets = (
        "import builtins\nClientLike = builtins.int\n",
        "from typing import TypeAlias\nClientLike: TypeAlias = int\n",
        "type ClientLike = int\n",
    )
    for snippet in snippets:
        tree = ast.parse(snippet)
        assert any(_is_alias_target(node) for node in tree.body)


def test_semantic_alias_to_a_named_domain_type_is_valid() -> None:
    assert not _primitive_aliases(ast.parse("ClientSelection = ClientCount\n"))


def _is_torch_state_dict_alias(tree: ast.Module) -> bool:
    return any(
        isinstance(node, ast.Assign)
        and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id == "StateDict"
        and ast.unparse(node.value) == "dict[str, torch.Tensor]"
        for node in tree.body
    )


def test_torch_state_dict_external_mapping_exception_is_exact_and_tested() -> None:
    assert _is_torch_state_dict_alias(parse(TYPES_MODULE))
    assert not _is_torch_state_dict_alias(ast.parse("StateDict = dict[str, object]\n"))

    modules = {
        path.relative_to(REPO_ROOT).as_posix()
        for path in source_files()
        if any(
            isinstance(node, ast.Name) and node.id == "StateDict" for node in ast.walk(parse(path))
        )
    }
    assert modules == {
        "src/ctk_android/types.py",
        "src/ctk_android/experiment/training.py",
    }


def test_constrained_scalars_and_newtypes_only_in_types_py() -> None:
    offenders: list[str] = []
    for path in source_files(TYPES_MODULE):
        for node in ast.walk(parse(path)):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                keywords = {keyword.arg for keyword in node.keywords}
                if node.func.id == "NewType" or (
                    node.func.id == "Field" and keywords & {"ge", "gt", "le", "lt"}
                ):
                    offenders.append(location(path, node.lineno))
    assert not offenders, offenders


def test_generic_constrained_aliases_are_not_referenced_outside_types_py() -> None:
    offenders: list[str] = []
    for path in source_files(TYPES_MODULE):
        for node in ast.walk(parse(path)):
            if isinstance(node, ast.Name):
                names = (node.id,)
            elif isinstance(node, ast.Attribute):
                names = (node.attr,)
            elif isinstance(node, ast.ImportFrom):
                names = tuple(alias.name for alias in node.names)
            else:
                continue
            for name in names:
                if name in GENERIC_CONSTRAINED_ALIASES:
                    offenders.append(f"{location(path, node.lineno)} references {name}")
    assert not offenders, offenders


def test_qualified_and_renamed_constrained_alias_mutations_are_detected() -> None:
    snippets = (
        "import ctk_android.types\nvalue: ctk_android.types.NonNegativeInt\n",
        "from ctk_android.types import NonNegativeInt as Count\nvalue: Count\n",
        "from ctk_android.types import PositiveFloat as Magnitude\nvalue: Magnitude\n",
    )
    for snippet in snippets:
        tree = ast.parse(snippet)
        names = {
            node.id if isinstance(node, ast.Name) else node.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Name | ast.Attribute)
        }
        imported = {
            alias.name
            for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom)
            for alias in node.names
        }
        assert names & GENERIC_CONSTRAINED_ALIASES or imported & GENERIC_CONSTRAINED_ALIASES


def test_aliases_in_types_py_are_unique() -> None:
    names = Counter(
        node.targets[0].id
        for node in parse(TYPES_MODULE).body
        if isinstance(node, ast.Assign)
        and isinstance(node.targets[0], ast.Name)
        and _is_alias_target(node)
    )
    duplicated = [name for name, count in names.items() if count > 1]
    assert not duplicated, duplicated


def test_enums_are_defined_only_in_enums_py() -> None:
    offenders = [
        f"{location(path, enum.lineno)} {enum.name}"
        for path in source_files(ENUMS_MODULE)
        for enum in _enum_classes(path)
    ]
    assert not offenders, offenders


def test_no_duplicate_enums_for_one_concept() -> None:
    enums = _enum_classes(ENUMS_MODULE)
    names = Counter(enum.name for enum in enums)
    assert not [name for name, count in names.items() if count > 1]
    value_sets: dict[frozenset[str], str] = {}
    duplicates: list[str] = []
    for enum in enums:
        values = frozenset(_members(enum).values())
        if not values:
            continue
        if values in value_sets:
            duplicates.append(f"{enum.name} duplicates {value_sets[values]}")
        value_sets[values] = enum.name
    assert not duplicates, duplicates


def _referenced_members(trees: list[ast.Module]) -> set[tuple[str, str]]:
    return {
        (node.value.id, node.attr)
        for tree in trees
        for node in ast.walk(tree)
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name)
    }


def _iterated_enums(trees: list[ast.Module]) -> set[str]:
    found: set[str] = set()
    for tree in trees:
        for node in ast.walk(tree):
            if isinstance(node, ast.For | ast.comprehension):
                candidates = [node.iter]
            elif isinstance(node, ast.Subscript):
                candidates = [node.value]
            elif (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id in {"list", "set", "tuple", "sorted", "frozenset"}
            ):
                candidates = node.args[:1]
            else:
                continue
            found.update(item.id for item in candidates if isinstance(item, ast.Name))
    return found


def _externally_parsed_enums() -> set[str]:
    annotations: list[ast.expr] = []
    for path in (CONFIG_MODULE, TYPES_MODULE):
        annotations.extend(
            item.annotation
            for node in ast.walk(parse(path))
            if isinstance(node, ast.ClassDef)
            for item in node.body
            if isinstance(item, ast.AnnAssign)
        )
        annotations.extend(
            node.value
            for node in parse(path).body
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Subscript)
        )
    for node in ast.walk(parse(CLI_MODULE)):
        if isinstance(node, ast.arg) and node.annotation is not None:
            annotations.append(node.annotation)
    return {
        node.id
        for annotation in annotations
        for node in ast.walk(annotation)
        if isinstance(node, ast.Name)
    }


def _configuration_tokens() -> set[str]:
    return {
        token
        for path in (REPO_ROOT / "configs").glob("*.yaml")
        for token in re.findall(r"[A-Za-z0-9_.]+(?:-[A-Za-z0-9_.]+)*", path.read_text("utf-8"))
    }


def _dead_members(
    enums: dict[str, dict[str, str]],
    trees: list[ast.Module],
    parsed: set[str],
    configured: set[str],
) -> list[str]:
    used = _referenced_members(trees)
    iterated = _iterated_enums(trees)
    return [
        f"{enum}.{member}"
        for enum, members in enums.items()
        for member, value in members.items()
        if (enum, member) not in used
        and enum not in iterated
        and not (enum in parsed or value in configured)
    ]


def test_every_enum_member_is_used_by_code_or_configuration() -> None:
    enums = {enum.name: _members(enum) for enum in _enum_classes(ENUMS_MODULE)}
    trees = [parse(path) for path in source_files()]
    dead = _dead_members(enums, trees, _externally_parsed_enums(), _configuration_tokens())
    assert not dead, dead


def test_dead_enum_member_mutation_is_detected_and_live_members_are_not() -> None:
    enums = {"Field": {"USED": "used", "DEAD": "dead"}, "Walked": {"ONE": "one"}}
    trees = [ast.parse("value = Field.USED\nfor item in Walked:\n    pass\nField(raw)\n")]
    assert _dead_members(enums, trees, set(), set()) == ["Field.DEAD"]


def _primitive_laundering_in_types(tree: ast.Module) -> list[str]:
    primitives = {"int", "float", "str", "bytes", "object", "Any"}
    containers = {"dict", "list", "set", "frozenset", "tuple", "Mapping", "Sequence"}
    offenders: list[str] = []
    for node in tree.body:
        if not (isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)):
            continue
        value = node.value
        bare = isinstance(value, ast.Name) and value.id in primitives
        inside = (
            isinstance(value, ast.Subscript)
            and isinstance(value.value, ast.Name)
            and value.value.id in containers
            and any(
                isinstance(item, ast.Name) and item.id in primitives
                for item in ast.walk(value.slice)
            )
        )
        if bare or inside:
            offenders.append(node.targets[0].id)
    return offenders


def test_types_module_does_not_launder_primitives_behind_names() -> None:
    assert _primitive_laundering_in_types(parse(TYPES_MODULE)) == ["ReferenceSeed", "StateDict"]


def test_types_module_laundering_mutations_are_detected() -> None:
    tree = ast.parse(
        "A = str\nB = dict[str, str]\nC = tuple[int, str]\nD = list[str]\n"
        "E = Annotated[int, Field(gt=0)]\nF = dict[ClientId, RowCount]\n"
    )
    assert _primitive_laundering_in_types(tree) == ["A", "B", "C", "D"]
