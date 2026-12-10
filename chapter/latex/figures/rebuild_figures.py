"""Render the chapter's plots and diagrams from the frozen results CSVs.

Run from the repository environment with Matplotlib and Pillow available.
Only the manuscript's PDF and TIFF graphic files are written.
"""

import csv
from functools import cache
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch
from matplotlib.ticker import MaxNLocator


DIRECTORY = Path(__file__).resolve().parent
CHAPTER = DIRECTORY.parents[1]
RESULTS = CHAPTER.parent / "results"
TIFF = CHAPTER / "figures_tif"
WIDTH = 6.6

INK = "#172c3b"
MUTED = "#495960"
NAVY = "#204e72"
RUST = "#935022"
PALE_BLUE = "#eaf0f5"
PALE_WARM = "#faf1e7"
PALE = "#f2f4f4"
WHITE = "#ffffff"
GRID = "#d6dde0"

plt.rcParams.update({
    "font.family": ["Lato", "DejaVu Sans"],
    "font.size": 9.5,
    "axes.labelsize": 9.5,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.labelcolor": INK,
    "axes.edgecolor": MUTED,
    "xtick.color": INK,
    "ytick.color": INK,
    "text.color": INK,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "pdf.fonttype": 42,
    "axes.unicode_minus": True,
})


@cache
def read_table(relative_path):
    with (RESULTS / relative_path).open(encoding="utf-8", newline="") as stream:
        return tuple(csv.DictReader(stream))


def row(path, **filters):
    matches = [
        record for record in read_table(path)
        if all(record[key] == value for key, value in filters.items())
    ]
    if len(matches) != 1:
        raise ValueError(f"{path} {filters}: expected one row, got {len(matches)}")
    return matches[0]


def percent(record, column):
    return float(record[column]) * 100


def effect(record, center="mean_difference", lower="ci_low", upper="ci_high"):
    return tuple(percent(record, column) for column in (center, lower, upper))


def finish(fig, name):
    fig.savefig(DIRECTORY / f"{name}.pdf", facecolor=WHITE,
                metadata={"CreationDate": None, "ModDate": None})
    TIFF.mkdir(exist_ok=True)
    fig.savefig(TIFF / f"{name}.tif", dpi=450, facecolor=WHITE,
                pil_kwargs={"compression": "tiff_lzw"})
    plt.close(fig)


def schematic(height):
    fig = plt.figure(figsize=(WIDTH, height))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 100), ylim=(0, 100))
    ax.set_axis_off()
    return fig, ax


def box(ax, x, y, w, h, heading, body="", face=PALE):
    patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=.3,rounding_size=1.5",
                           linewidth=.65, facecolor=face, edgecolor=GRID)
    ax.add_patch(patch)
    if body:
        ax.text(x + w / 2, y + .70 * h, heading, ha="center", va="center",
                weight="bold", size=9.7)
        ax.text(x + w / 2, y + .31 * h, body, ha="center", va="center",
                color=MUTED, size=8.8, linespacing=1.12)
    else:
        ax.text(x + w / 2, y + h / 2, heading, ha="center", va="center",
                weight="bold", size=9.5)


def arrow(ax, x1, y1, x2, y2, **options):
    properties = {"arrowstyle": "-|>", "color": MUTED, "lw": .9,
                  "mutation_scale": 10, **options}
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=properties)


def exposure():
    fig, ax = schematic(3.75)
    box(ax, 2, 82, 47, 15, "Select a family and target",
        "Use fit and held-out support to establish eligibility.", PALE_BLUE)
    box(ax, 55, 82, 43, 15, "Fix the per-client fit volume",
        "Start from the same seed-specific fit order.", PALE_BLUE)
    arrow(ax, 49, 89.5, 55, 89.5)
    arrow(ax, 76, 82, 76, 77.4)

    fractions = (4, 43, 63, 83)
    for x, label in zip(fractions, ("Learning condition", "Target fit", "Peer fit", "Learner")):
        ax.text(x, 73.4, label, weight="bold", size=9.5, va="center")
    ax.hlines(69.6, 3, 97, color=MUTED, linewidth=.65)
    rows = [
        ("Local reference", "Exclude", "Unused", "Local only"),
        ("Absent everywhere", "Exclude", "Exclude", "Collaborative"),
        ("Peer present", "Exclude", "Allow", "Collaborative"),
        ("Full exposure", "Allow", "Allow", "Collaborative"),
    ]
    for index, values in enumerate(rows):
        y = 63 - 9.3 * index
        if index in (1, 2):
            ax.axhspan(y - 4, y + 4, xmin=.027, xmax=.973, color=PALE_BLUE, zorder=-1)
        for x, label in zip(fractions, values):
            ax.text(x, y, label, va="center", size=9.2)
    ax.hlines(31.8, 3, 97, color=MUTED, linewidth=.65)
    ax.text(50, 27, "Fill vacated slots from eligible fit rows. Hold the held-out test masks fixed.",
            ha="center", va="center", size=9.1, color=MUTED)
    arrow(ax, 50, 23.6, 50, 20)
    box(ax, 2, 4, 47, 15, "Calibrate every target and arm",
        "Use each target's benign calibration rows.")
    box(ax, 55, 4, 43, 15, "Score the same family test rows",
        "Compare peer, all-absent and local recall.")
    arrow(ax, 49, 11.5, 55, 11.5)
    finish(fig, "ctk-exposure")


def cohort():
    fig, ax = schematic(3.58)
    box(ax, 2, 81, 43, 15, "LAMDA static release", "925 binary inputs after encoding", PALE_BLUE)
    box(ax, 55, 81, 43, 15, "AndroZoo metadata", "Package name and market information", PALE_BLUE)
    arrow(ax, 23, 81, 37, 72)
    arrow(ax, 77, 81, 63, 72)
    box(ax, 15, 58, 70, 14, "Link and validate 1,008,381 records",
        "Join by SHA-256 and check VirusTotal count agreement.")
    arrow(ax, 50, 58, 50, 52)
    box(ax, 15, 37, 70, 15, "Retain 832,165 records in four domains",
        "Anzhi, AppChina, Google Play before June 2019, and Play from June 2019.", PALE_WARM)
    arrow(ax, 50, 37, 50, 31)
    box(ax, 15, 17, 70, 14, "Group identities across domains",
        "Keep transitive package and exact-vector matches together.")
    for x, label in ((23, "Fit 60%"), (50, "Calibrate 20%"), (77, "Test 20%")):
        arrow(ax, 50, 17, x, 11)
        box(ax, x - 11, 2, 22, 9, label, face=PALE_BLUE)
    finish(fig, "ctk-cohort")


def training():
    fig, ax = schematic(3.45)
    box(ax, 2, 76, 29, 18, "1. Broadcast", "Send the round's shared\nparameters to clients.", PALE_BLUE)
    box(ax, 35.5, 76, 29, 18, "2. Fit on each client", "Train two local epochs\non selected fit data.", PALE_BLUE)
    box(ax, 69, 76, 29, 18, "3. Aggregate", "Weight client parameters\nby selected fit count.", PALE_BLUE)
    arrow(ax, 31, 85, 35.5, 85)
    arrow(ax, 64.5, 85, 69, 85)
    arrow(ax, 84, 75, 17, 75, connectionstyle="arc3,rad=-.2")
    ax.text(50, 55.7, "Repeat for 20 synchronous rounds", ha="center", va="center",
            color=MUTED, size=9)
    arrow(ax, 85, 74, 85, 49)
    box(ax, 57, 34, 41, 15, "Final shared score", "Evaluate directly or adapt per client.")
    box(ax, 2, 34, 41, 15, "Separate local comparator",
        "Fit a detector on each target's own fit rows.")
    arrow(ax, 77, 34, 61, 24)
    arrow(ax, 23, 34, 39, 24)
    box(ax, 15, 4, 70, 20, "Calibrate separately, then test",
        "Derive each arm's cutoff from benign calibration rows.\nApply it to held-out applications.", PALE_WARM)
    finish(fig, "ctk-training")


def style(ax, axis="x", zero=True):
    ax.set_axisbelow(True)
    ax.grid(axis=axis, color=GRID, lw=.55)
    if zero:
        if axis == "x":
            ax.axvline(0, color=MUTED, lw=.9, zorder=1)
        else:
            ax.axhline(0, color=MUTED, lw=.9, zorder=1)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_linewidth(.65)
    ax.tick_params(axis="y", length=0, pad=4)
    ax.tick_params(axis="x", length=3, width=.6)


def markers(ax, y, values, color=NAVY, mark="o", filled=True):
    mean, low, high = values
    ax.errorbar(mean, y, xerr=[[mean - low], [high - mean]], fmt=mark,
                color=color, mfc=color if filled else WHITE, mec=color,
                markersize=5, capsize=2.5, elinewidth=1.15, zorder=3)


def labels(ax, names):
    ax.set_yticks(range(len(names)), names)
    ax.set_ylim(len(names) - .45, -.55)


def primary():
    fig, (levels, contrasts) = plt.subplots(1, 2, figsize=(WIDTH, 2.4),
                                           gridspec_kw={"width_ratios": (1, 1.17)})
    fig.subplots_adjust(left=.225, right=.982, top=.86, bottom=.235, wspace=.51)
    levels.set_title("Arm levels", loc="left")
    names = ("Local reference", "FedAvg absent", "FedAvg peer", "FedAvg full")
    labels(levels, names)
    for i, (learner, condition) in enumerate(
        (("local", "peer-present"), ("fedavg", "family-absent-everywhere"),
         ("fedavg", "peer-present"), ("fedavg", "full-exposure"))
    ):
        arm = row("tables/primary-arm-comparison.csv", learner=learner, condition=condition)
        val = percent(arm, "federation-unseen-recall")
        color = NAVY if i == 2 else MUTED
        levels.plot(val, i, "o", color=color, mfc=color if i == 2 else WHITE, zorder=3)
        levels.text(val + 1.15, i, f"{val:.2f}", va="center", size=8.8, color=color)
    levels.set_xlim(46, 74)
    levels.set_xticks([50, 60, 70])
    levels.set_xlabel("Recall (%)")
    style(levels, zero=False)

    contrasts.set_title("Paired effects", loc="left")
    labels(contrasts, ("Pooling", "CTK", "Total"))
    for i, name in enumerate(("pooling-gain", "ctk-gain", "total-gain")):
        record = row("tables/collaboration-decomposition.csv", experiment="controlled-exposure",
                     alpha="0.05", learner="fedavg", metric="federation-unseen-recall",
                     estimand=name, contrast_family="primary")
        val = effect(record)
        markers(contrasts, i, val, color=NAVY if i == 1 else MUTED, filled=i == 1)
    contrasts.set_xlim(-6, 19)
    contrasts.set_xticks([-5, 0, 5, 10, 15])
    contrasts.set_xlabel("Recall change (pp)")
    style(contrasts)
    finish(fig, "ctk-primary")


def controls():
    fig, ax = plt.subplots(figsize=(WIDTH, 3.05))
    fig.subplots_adjust(left=.355, right=.975, top=.87, bottom=.28)
    common = {"learner": "fedavg", "alpha": "0.05"}
    permutation = effect(row(
        "tables/ctk-robustness-synthesis.csv", **common,
        scope="family-label-permutation-control", metric="federation-unseen-recall",
    ))
    fresh = effect(row(
        "permutation-control/permutation-control-audit.csv", **common,
        experiment="family-permutation-control", metric="federation-unseen-recall",
    ))
    def design(path, scope, contrast):
        return effect(row(f"design-studies/{path}", **common, scope=scope,
                          population="federation-wide", contrast=contrast), center="mean")
    names = ("Original permutation", "Fresh permutation", "Wrong family − absent",
             "Correct family − wrong family", "Matched replacement · primary",
             "Matched replacement · replication")
    points = [
        (permutation, MUTED, "o", False),
        (fresh, NAVY, "^", False),
        (design("controls-effects.csv", "pooled-family-sets", "placebo-effect"), NAVY, "^", False),
        (design("controls-effects.csv", "pooled-family-sets", "ctk-minus-placebo-effect"), NAVY, "^", True),
        (design("controls-matched-replacement-effects.csv", "primary-set", "ctk-mean-aggregation"), RUST, "s", False),
        (design("controls-matched-replacement-effects.csv", "replication-set", "ctk-mean-aggregation"), RUST, "s", False),
    ]
    labels(ax, names)
    ax.axvspan(-3, 3, color=PALE, zorder=0)
    for i, (estimate, color, mark, filled) in enumerate(points):
        markers(ax, i, estimate, color, mark, filled)
    style(ax)
    ax.set_xlim(-4.8, 15)
    ax.set_xticks([-3, 0, 3, 6, 9, 12, 15])
    ax.set_xlabel("Federation-wide recall change (pp)")
    handles = [
        Line2D([], [], marker="o", color=MUTED, linestyle="none", mfc=WHITE,
               label="Original confirmatory control"),
        Line2D([], [], marker="^", color=NAVY, linestyle="none", mfc=WHITE,
               label="Prospective"),
        Line2D([], [], marker="s", color=RUST, linestyle="none", mfc=WHITE,
               label="Post-hoc"),
    ]
    fig.legend(handles=handles, ncol=3, loc="lower center", bbox_to_anchor=(.53, .018),
               frameon=False, fontsize=9, columnspacing=1.3)
    finish(fig, "ctk-controls")


def heterogeneity():
    fig, (families, clients) = plt.subplots(1, 2, figsize=(WIDTH, 3.4))
    fig.subplots_adjust(left=.155, right=.97, top=.85, bottom=.18, wspace=.52)
    families.set_title("By family", loc="left")
    clients.set_title("By target client", loc="left")
    family_names = ("revmob", "leadbolt", "adwo", "airpush", "gappusin", "hiddad", "dowgin")
    labels(families, family_names)
    for i, family in enumerate(family_names):
        record = row("evidence-statistics/evidence-focal-effects.csv",
                     mode="confirmatory", experiment="focal-family-absence", salt="0",
                     alpha="0.05", learner="fedavg", population="federation-wide",
                     family=family, estimand="ctk-gain")
        markers(families, i, effect(record), color=NAVY, filled=True)
    families.set_xlim(-6, 48)
    families.set_xticks([0, 10, 20, 30, 40])
    families.set_xlabel("CTK (pp)")
    style(families)
    specs = (("anzhi", "Anzhi"), ("appchina", "AppChina"),
             ("play-early", "Play early"), ("play-late", "Play late"))
    records = [row("tables/client-ctk-analysis.csv", client=key, learner="fedavg",
                   alpha="0.05", population="federation-wide") for key, _ in specs]
    labels(clients, [f"{name}\n({record['contributing_seeds']} seeds)"
                     for (_, name), record in zip(specs, records)])
    for i, record in enumerate(records):
        markers(clients, i, effect(record, "ctk_gain", "ctk_ci_low", "ctk_ci_high"),
                color=RUST, mark="s", filled=False)
    clients.set_xlim(-6, 58)
    clients.set_xticks([0, 15, 30, 45])
    clients.set_xlabel("CTK (pp)")
    style(clients)
    finish(fig, "ctk-heterogeneity")


def dose():
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 2.9), sharey=True)
    fig.subplots_adjust(left=.098, right=.976, bottom=.28, top=.87, wspace=.16)
    doses = (10, 25, 50, 100, 200)
    for ax, (population, name) in zip(axes, (("own-domain", "Own domain"),
                                             ("federation-wide", "Federation-wide"))):
        ax.set_title(name, loc="left")
        for learner, color, mark, filled in (("fedavg", NAVY, "o", True),
                                              ("central", RUST, "s", False)):
            for x in doses:
                record = row("design-studies/exact-dose-effects.csv",
                             scope="pooled-family-sets", learner=learner, population=population,
                             alpha="0.05", contrast="ctk-at-dose", level=str(x))
                v, low, high = effect(record, center="mean")
                ax.errorbar(x, v, yerr=[[v - low], [high - v]], fmt=mark, color=color,
                            mfc=color if filled else WHITE, mec=color, ms=4.8, capsize=2,
                            elinewidth=1.05, zorder=3)
        style(ax, axis="y")
        ax.axhline(3, color=MUTED, lw=.7, ls=":", zorder=2)
        ax.plot(0, 0, marker="x", color=MUTED, ms=5, linestyle="none", zorder=3)
        ax.set_xticks([10, 25, 50, 100, 200])
        ax.set_xlim(-4, 211)
        ax.set_ylim(-2, 24)
    axes[0].set_ylabel("Family-macro CTK (pp)")
    fig.supxlabel("Effective fit examples per selected family across peers", y=.131, size=9.6)
    handles = [Line2D([], [], marker="o", color=NAVY, linestyle="none", label="FedAvg"),
               Line2D([], [], marker="s", color=RUST, linestyle="none", mfc=WHITE, label="Central"),
               Line2D([], [], linestyle=":", color=MUTED, label="3 pp practical benchmark")]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=9)
    finish(fig, "ctk-dose")


def tradeoffs():
    fig, axes = plt.subplots(1, 3, figsize=(WIDTH, 2.5), sharey=True)
    fig.subplots_adjust(left=.196, right=.983, top=.83, bottom=.24, wspace=.28)
    methods = (("fedavg", "FedAvg"), ("fedprox", "FedProx"),
               ("fedavg-finetune", "Fine-tuning"), ("blend", "Blend"), ("central", "Central"))
    comparisons = (
        ("own-domain-unseen-recall-change", "Own-domain\nunseen", (-4, 13)),
        ("known-family-recall-change", "Nonhidden\nmalware", (-6.5, 4)),
        ("worst-client-unseen-recall-change", "Worst-client\nunseen", (-2, 24)),
    )
    labels(axes[0], [name for _, name in methods])
    for ax, (measure, name, limits) in zip(axes, comparisons):
        ax.set_title(name, loc="left", linespacing=1.05)
        for i, (key, _) in enumerate(methods):
            record = row("tables/federated-arm-tradeoff.csv", learner=key,
                         comparison="versus-local", measure=measure)
            markers(ax, i, effect(record), NAVY if i == 0 else MUTED, filled=i == 0)
        ax.set_xlim(*limits)
        ax.xaxis.set_major_locator(MaxNLocator(4, integer=True))
        style(ax)
    fig.supxlabel("Paired recall change relative to local training (pp)", y=.055, size=9.6)
    finish(fig, "ctk-tradeoff")


def temporal():
    fig = plt.figure(figsize=(WIDTH, 3.75))
    timeline = fig.add_axes([.01, .73, .98, .25], xlim=(0, 100), ylim=(0, 100))
    timeline.set_axis_off()
    for x, w, heading, body, face in (
        (2, 29, "Fit", "Before 2018", PALE_BLUE),
        (36, 28, "Calibrate", "Calendar 2018", PALE),
        (69, 29, "Test", "2019 onward", PALE_WARM),
    ):
        box(timeline, x, 23, w, 65, heading, body, face)
    arrow(timeline, 31, 55.5, 36, 55.5)
    arrow(timeline, 64, 55.5, 69, 55.5)
    ax = fig.add_axes([.302, .24, .665, .455])
    specs = (
        ("temporal-permissions", "Permissions · chronological"),
        ("temporal-reference", "Permissions · randomized"),
        ("temporal-wide", "Wide static · chronological"),
        ("temporal-wide-reference", "Wide static · randomized"),
    )
    labels(ax, [name for _, name in specs])
    for i, (experiment, _) in enumerate(specs):
        for delta, metric, color, shape, filled in (
            (-.11, "federation-unseen-recall", NAVY, "o", True),
            (.11, "own-domain-unseen-recall", RUST, "s", False),
        ):
            record = row("evidence-statistics/evidence-effects.csv", mode="temporal",
                         experiment=experiment, salt="0", alpha="0.05", learner="fedavg",
                         metric=metric, estimand="ctk-gain")
            markers(ax, i + delta, effect(record), color, shape, filled)
    style(ax)
    ax.set_xlim(-8, 35)
    ax.set_xticks([-5, 0, 5, 10, 15, 20, 25, 30, 35])
    ax.set_xlabel("FedAvg CTK (pp)")
    handles = [Line2D([], [], marker="o", color=NAVY, linestyle="none", label="Federation-wide"),
               Line2D([], [], marker="s", color=RUST, linestyle="none", mfc=WHITE, label="Own domain")]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(.62, .008),
               ncol=2, frameon=False, fontsize=9.2)
    finish(fig, "ctk-temporal")


if __name__ == "__main__":
    for render in (exposure, cohort, training, primary, controls, heterogeneity, dose, tradeoffs, temporal):
        render()
