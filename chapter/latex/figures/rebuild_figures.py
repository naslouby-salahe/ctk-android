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
    "font.family": "DejaVu Sans",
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


def sample(ax, x, y, kind):
    marker, color, fill = {
        "family": ("^", NAVY, NAVY),
        "other": ("o", MUTED, WHITE),
        "benign": ("s", MUTED, MUTED),
        "excluded": ("^", NAVY, WHITE),
        "replacement": ("o", MUTED, WHITE),
    }[kind]
    ax.plot(x, y, marker=marker, color=color, markerfacecolor=fill, markersize=6,
            markeredgewidth=.85, linestyle="none", zorder=3)
    if kind in {"excluded", "replacement"}:
        ax.plot(x, y, marker="x" if kind == "excluded" else "+", color=INK,
                markersize=5, markeredgewidth=.8, linestyle="none", zorder=4)


def exposure():
    fig, ax = schematic(4.0)
    ax.text(2, 96, "Assign one malware family to a target", weight="bold", size=10.4, va="center")
    ax.text(2, 90, "Apply each exposure rule, then fill the same number of fit slots per client.",
            color=MUTED, size=9, va="center")
    specs = (
        ("Local baseline", "Local model", (("replacement", "other", "benign"), (), ())),
        ("Absent everywhere", "Collaborative model",
         (("replacement", "other", "benign"), ("replacement", "other", "benign"),
          ("other", "other", "benign"))),
        ("Peer present", "Collaborative model",
         (("replacement", "other", "benign"), ("family", "other", "benign"),
          ("other", "other", "benign"))),
        ("Full exposure", "Central reference",
         (("family", "other", "benign"), ("family", "other", "benign"),
          ("other", "other", "benign"))),
    )
    centers = (13, 37.7, 62.3, 87)
    for center, (title, model, samples) in zip(centers, specs):
        panel = FancyBboxPatch((center - 11.8, 49), 23.6, 36,
                               boxstyle="round,pad=.15,rounding_size=1.1",
                               facecolor=PALE_BLUE if title == "Peer present" else PALE,
                               edgecolor=GRID, linewidth=.65)
        ax.add_patch(panel)
        ax.text(center, 80.5, title, ha="center", va="center", weight="bold", size=9.35)
        for y, label, row_kinds in zip((72.8, 65.2, 57.6), ("Target", "Peer A", "Peer B"), samples):
            ax.text(center - 9.7, y, label, va="center", size=8.55)
            if row_kinds:
                if row_kinds[0] == "replacement":
                    sample(ax, center - .5, y, "excluded")
                    arrow(ax, center + .9, y, center + 3.5, y,
                          mutation_scale=6, shrinkA=0, shrinkB=0)
                for x, kind in zip((center + 4.6, center + 7.1, center + 9.55), row_kinds):
                    sample(ax, x, y, kind)
            else:
                ax.text(center + 6.6, y, "Unused", va="center", ha="center", color=MUTED, size=8.4)
        arrow(ax, center, 49, center, 45, mutation_scale=8)
        ax.text(center, 42, model, ha="center", va="center", size=8.65, weight="bold")
    for x, kind, label in (
        (3, "family", "Selected family"), (24, "other", "Other malware"),
        (44.5, "benign", "Benign"), (59, "excluded", "Excluded"),
        (76, "replacement", "Replacement"),
    ):
        sample(ax, x, 34.5, kind)
        ax.text(x + 2, 34.5, label, ha="left", va="center", size=8.6)
    box(ax, 2, 21, 96, 8.5,
        "Calibrate each arm on target benign rows and test on the same family rows",
        face=PALE)
    for x0, x1, y, text in (
        (13, 37.7, 14.5, "Pooling = absent − local"),
        (37.7, 62.3, 14.5, "CTK = peer − absent"),
        (13, 62.3, 4.3, "Total = peer − local"),
    ):
        arrow(ax, x0, y, x1, y, arrowstyle="|-|", shrinkA=0, shrinkB=0, mutation_scale=6,
              color=NAVY if text.startswith("CTK") else MUTED)
        ax.text((x0 + x1) / 2, y + 3.1, text, ha="center", va="center", size=8.5,
                weight="bold" if text.startswith("CTK") else "normal")
    ax.text(87, 13.5, "Empirical headroom\nreference", ha="center", va="center",
            size=8.7, color=MUTED, linespacing=1.05)
    finish(fig, "ctk-exposure")


def cohort():
    fig, ax = schematic(3.5)
    box(ax, 7, 85, 40, 12, "LAMDA static release", "925 binary features after encoding", PALE_BLUE)
    box(ax, 53, 85, 40, 12, "AndroZoo metadata", "Package names and market records", PALE_BLUE)
    arrow(ax, 27, 85, 38, 80)
    arrow(ax, 73, 85, 62, 80)
    box(ax, 15, 67, 70, 13, "Link 1,008,381 records by SHA-256",
        "Validate labels and check VirusTotal count agreement.")
    arrow(ax, 50, 67, 50, 63)
    box(ax, 15, 50, 70, 13, "Filter markets and form four client domains",
        "Anzhi, AppChina, and Google Play split at June 2019", PALE_WARM)
    arrow(ax, 50, 50, 50, 46)
    box(ax, 15, 33, 70, 13, "Group identities across domains",
        "Keep transitive package and exact-vector matches together.")
    for x, label in ((23, "Fit 60%"), (50, "Calibrate 20%"), (77, "Test 20%")):
        arrow(ax, 50, 33, x, 26.5)
        box(ax, x - 11, 18, 22, 8.5, label, face=PALE_BLUE)
    ax.hlines(13.9, 23, 77, color=MUTED, linewidth=.8)
    for x in (23, 50, 77):
        ax.vlines(x, 13.9, 17.6, color=MUTED, linewidth=.8)
    arrow(ax, 50, 13.9, 50, 9.8)
    box(ax, 15, 1, 70, 8.6, "Check support and assign target–family exposure")
    finish(fig, "ctk-cohort")


def training():
    fig, ax = schematic(3.5)
    ax.text(2, 94, "Model training", size=10.4, weight="bold", va="center")
    box(ax, 2, 66, 20, 15, "Server model", "Current parameters", PALE_BLUE)
    for y, label in ((82, "Client 1"), (67, "Client 2"), (52, "Other clients")):
        box(ax, 36, y, 24, 11, label, "Two local epochs")
        arrow(ax, 22, 73.5, 36, y + 5.5)
        arrow(ax, 60, y + 5.5, 75, 73.5)
    box(ax, 75, 65.5, 23, 16, "Aggregate", "Weight by fit count", PALE_BLUE)
    ax.plot([87, 87, 21], [82, 96.5, 96.5], color=MUTED, linewidth=.85)
    arrow(ax, 21, 96.5, 21, 81.2, shrinkA=0)
    ax.text(50, 96.5, "Repeat for 20 rounds", ha="center", va="center", size=8.9,
            color=MUTED, bbox={"facecolor": WHITE, "edgecolor": "none", "pad": 2})
    ax.text(28.1, 58.5, "Broadcast", ha="center", va="center", size=8.15, color=MUTED)
    ax.text(67.8, 58.5, "Return states", ha="center", va="center", size=8.15, color=MUTED)
    arrow(ax, 86.5, 65.5, 86.5, 50)
    box(ax, 75, 40, 23, 10, "Final shared model", face=PALE_BLUE)
    ax.hlines(37, 2, 98, color=GRID, linewidth=.8)
    ax.text(2, 31, "Client-specific calibration and evaluation", weight="bold", size=10.4, va="center")
    arrow(ax, 86.5, 40, 86.5, 24)
    box(ax, 2, 5, 27, 19, "Calibration scores", "Use target benign rows.")
    box(ax, 35.5, 5, 29, 19, "Client threshold", "Use the benign quantile.", PALE_WARM)
    box(ax, 71, 5, 27, 19, "Held-out test rows", "Score and apply cutoff.")
    arrow(ax, 29, 14.5, 35.5, 14.5)
    arrow(ax, 64.5, 14.5, 71, 14.5)
    # The final model provides the scores for both calibration and test.
    ax.plot([86.5, 16], [26.5, 26.5], color=MUTED, linewidth=.8)
    arrow(ax, 16, 26.5, 16, 24, shrinkA=0, mutation_scale=8)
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
        ax.annotate("0", xy=(0, -2), xytext=(-4, -7), textcoords="offset points",
                    ha="center", va="top", size=8.5, annotation_clip=False)
        ax.tick_params(axis="x", labelsize=8.5)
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
