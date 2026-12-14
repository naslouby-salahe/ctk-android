"""Read-only Phase 5 verification. Run with chapter/.migration/.venv/bin/python.
Builds in a private scratch directory. No research scripts are executed.
"""
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from docx import Document
from docx.oxml.ns import qn
from PIL import Image
import pymupdf

HERE = Path(__file__).resolve().parent
CHAPTER = HERE.parents[1]
MIGRATION = CHAPTER / ".migration"
MASTER = CHAPTER / "CTK-Android_Chapter.docx"
REVIEW = CHAPTER / "submission/CTK-Android_Review.docx"
SOURCE = CHAPTER / "latex"
DEFER = {"Table 1": 1, "Figure 2": 2, "Figure 3": 1, "Figure 5": 2, "Figure 6": 1,
         "Figure 7": 2, "Table 7": 1, "Figure 9": 1, "Figure 4": 1, "Table 6": 1}

# Keep formatting adjustments separate from the archived migration scripts.
LAYOUT = """
for para in doc.paragraphs:
    if para.text.endswith(("giving recall", "paired contrasts are")):
        para.paragraph_format.keep_with_next = True
glossary = False
for para in doc.paragraphs:
    if para.text == "Conclusion":
        para.paragraph_format.keep_with_next = True
    if para.text.startswith(("CTK-Android separates", "Some exposure gains")):
        para.paragraph_format.keep_with_next = True
        para.paragraph_format.keep_together = True
    if para.text == "Key Terms and Definitions":
        glossary = True
    if glossary:
        para.paragraph_format.keep_together = True
        para.paragraph_format.space_after = Pt(7)
"""

def anonymize(src, dst):
    doc = Document(src)
    for p in doc.paragraphs:
        if p.style.name.startswith("Author "):
            p._p.getparent().remove(p._p)
        elif p.text.startswith("The repository at"):
            for link in p._p.xpath(".//w:hyperlink"):
                doc.part.drop_rel(link.get(qn("r:id")))
            p.clear().add_run("The public repository address and revision identifiers are withheld "
                              "for double-anonymized review. Separate revisions identify the archived "
                              "evidence and the code used for execution and analysis.")
        if p.text.replace(chr(160), " ").startswith("Table 3."):
            p.paragraph_format.page_break_before = True
    for key, rel in list(doc.part.rels.items()):
        if rel.is_external and "naslouby" in rel.target_ref:
            doc.part.drop_rel(key)
    doc.save(dst)
    with ZipFile(dst) as z:
        for name in z.namelist():
            if name.endswith((".xml", ".rels")):
                assert not re.search(rb"Naslouby|Hrimech|Lachgar|Berrechid|LAMSAD|L2IS|9bf24e3|36807f0|"
                                     rb"Cadi Ayyad|Hassan First|naslo|Marrakech", z.read(name), re.I), name

def verify(tmp):
    scripts = tmp / "scripts"
    scripts.mkdir()
    stage = tmp / "staging"
    stage.mkdir()
    (tmp / ".venv").symlink_to(MIGRATION / ".venv", target_is_directory=True)
    (stage / "float_defer.json").write_text(json.dumps(DEFER))
    for src in (MIGRATION / "scripts").glob("*.py"):
        code = src.read_text().replace("/home/naslouby/Projects/ctk-android/chapter/.migration", str(tmp))
        code = code.replace("/home/naslouby/Projects/ctk-android/chapter/latex", str(SOURCE))
        if src.name == "build_docx.py":
            code = code.replace("cp = doc.core_properties", "cp = doc.core_properties\n" + LAYOUT)
        (scripts / src.name).write_text(code)

    def run(script, *args):
        subprocess.run([sys.executable, scripts / (script + ".py"), *args], cwd=tmp, check=True)

    run("ltx_ir")
    ir = json.loads((stage / "ir.json").read_text())
    assert not ir["warnings"]
    run("render_cites")
    run("build_docx", tmp / "raw.docx")
    run("finalize_docx", "raw.docx", "master.docx")
    anonymize(tmp / "master.docx", tmp / "redacted.docx")
    run("finalize_docx", "redacted.docx", "review.docx")
    for rebuilt, expected in [("master.docx", MASTER), ("review.docx", REVIEW)]:
        assert (tmp / rebuilt).read_bytes() == expected.read_bytes(), expected
        run("audit_integrity", rebuilt, "audit.json")
        assert not json.loads((tmp / "audit.json").read_text())["problems"]
    run("audit_g3g4_refs", MASTER, "g3.json")
    report = json.loads((tmp / "g3.json").read_text())
    assert report["g3_numbers"]["only_in_latex_source"] == {".18": 1, "3": 1, "0.25": 1, "2": 2, "0.24": 1}
    assert not report["g3_numbers"]["only_in_docx"]
    assert not report["reference_audit"]["failed_checks"]
    assert report["citations"]["found_in_order"] == report["citations"]["expected"] == 48
    doc = Document(MASTER)
    assert len(doc.tables) == 8 and len(doc.inline_shapes) == 9
    assert len(doc.element.xpath(".//m:oMath")) == 16
    assert not doc.element.xpath(".//w:ins|.//w:del|.//w:vanish|.//w:commentRangeStart")
    cites = json.loads((stage / "cites_rendered.json").read_text())["cites"]
    tables = [b["table"] for b in ir["blocks"] if b["type"] == "table"]
    count = 0
    for source, table in zip(tables, doc.tables, strict=True):
        assert table.rows[0]._tr.xpath(".//w:tblHeader")
        for row, actual in zip(source["rows"], table.rows, strict=True):
            for cell, tc in zip(row["cells"], actual._tr.tc_lst, strict=True):
                expected = "".join(cites[r["cid"]] if r["k"] == "cite" else
                                   r["tex"] if r["k"] == "math" else r["text"]
                                   for r in cell["runs"])
                observed = "".join(tc.xpath(".//w:t/text()"))
                assert expected.replace(r"\;", " ").split() == observed.replace("−", "-").split()
                count += 1
    assert count == 258
    for block in ir["blocks"]:
        if block["type"] != "figure":
            continue
        n = block["number"]
        image_id = doc.inline_shapes[n-1]._inline.xpath(".//a:blip")[0].get(qn("r:embed"))
        embedded = Image.open(io.BytesIO(doc.part.related_parts[image_id].blob))
        file = CHAPTER / "figures_submission" / f"Figure_{n}.tif"
        with Image.open(file) as tif, pymupdf.open(SOURCE / block["image"]) as pdf:
            assert not pdf[0].get_images() and len(pdf) == 1
            assert tif.width == 3960 and tif.n_frames == 1 and tif.info["dpi"] == (600, 600)
            assert tif.mode == "RGB" and file.stat().st_size < 100_000_000
            assert tif.tobytes() == embedded.tobytes() == pdf[0].get_pixmap(dpi=600).samples
    if (HERE / "state.json").exists():
        for path, sha in json.loads((HERE / "state.json").read_text())["sha256"].items():
            assert hashlib.sha256((CHAPTER / path).read_bytes()).hexdigest() == sha, path
    print("Word master and review copy reproduced exactly. Figure sources, TIFFs and embedded pixels match.")

if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enforce the audit assertions")
    with tempfile.TemporaryDirectory(prefix="ctk-proof-") as tmp:
        verify(Path(tmp))
