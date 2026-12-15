#!/usr/bin/env python3
"""
Publication-quality figures. Additive to the pipeline: this does NOT replace
src/04_figures.py, which still produces the working figures used during
analysis. This script writes the manuscript set to results/figures/.

Output: vector PDF (the submission format) plus 300 dpi PNG (for slides and
for inspection), one pair per figure.

Figure set
----------
  Fig 1  curated network, with the three interception points marked
  Fig 2  outcome across all 64 environments, both architectures
  Fig 3  counter-arm specificity of single perturbations  (the headline)
  Fig 4  validation summary, including the architecture split

Palette
-------
Validated with the data-viz validator before any plotting code was written.

  categorical  #257de0 blue, #f47230 orange, #00b894 aqua
               all-pairs: worst CVD dE 12.6 (deutan), worst normal-vision
               dE 23.0 -- clears the >=8 CVD target and the >=15 normal floor.
  ordinal blue #84b9f3 #338ced #2370cd #0f4a96  (monotone L, all gaps >= 0.06)

Two palettes were REJECTED by the validator and are recorded here so nobody
re-proposes them:
  - status good/critical (#0aac23 green vs #dc3c3d red) for match/mismatch:
    CVD dE 4.0 deutan. The classic red/green failure. Replaced by blue/orange.
  - blue/orange/red and blue/orange/violet for the network: normal-vision
    dE 12.0 and CVD dE 4.9 respectively.

Blue and orange and aqua all sit below 3:1 contrast on white, so the relief
rule applies: every coloured mark in these figures carries a visible text
label or glyph, never colour alone.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(HERE, "results")
FIGDIR = os.path.join(RESULTS, "figures")
PHASE1 = os.path.join(HERE, "phase1")
os.makedirs(FIGDIR, exist_ok=True)

# ---- validated palette ----------------------------------------------------
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
ORD = ["#84b9f3", "#338ced", "#2370cd", "#0f4a96"]
INK, INK2 = "#191919", "#666666"
GRID, AXIS = "#e7e7e7", "#c2c2c2"
SURF = "#ffffff"
FILL_OFF = "#f4f4f4"          # near-surface "not rescued" cell
BOX_FILL = "#ffffff"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans"],
    "font.size": 8,
    "axes.labelsize": 8,
    "axes.titlesize": 9,
    "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5,
    "legend.fontsize": 7.5,
    "figure.facecolor": SURF,
    "axes.facecolor": SURF,
    "savefig.facecolor": SURF,
    "axes.edgecolor": AXIS,
    "axes.linewidth": 0.6,
    "xtick.color": INK2,
    "ytick.color": INK2,
    "text.color": INK,
    "axes.labelcolor": INK,
    "pdf.fonttype": 42,        # embed TrueType, not Type 3 - journals require it
    "ps.fonttype": 42,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.02,
})

INPUTS = ["phage_infection", "capsid_epitope_B1", "capsid_epitope_B2",
          "tad_sensor_blocker", "signal_sponge", "signal_glycosidase"]


def save(fig, name):
    for ext in ("pdf", "png"):
        p = os.path.join(FIGDIR, f"{name}.{ext}")
        # Drop the embedded creation timestamp from the PDF. Without this every
        # rebuild writes a different byte stream for identical artwork, so all
        # four figures show as modified on every run - the same false-change
        # problem the line-ending fix solved for the CSVs.
        meta = {"CreationDate": None} if ext == "pdf" else {}
        fig.savefig(p, dpi=300, metadata=meta)
    plt.close(fig)
    print(f"  wrote {name}.pdf / .png")


# ===========================================================================
# Figure 1 - the curated network
# ===========================================================================

def node_box(ax, x, y, w, h, label, fill=BOX_FILL, edge=INK2, lw=0.8,
             fontsize=7.2, weight="normal", color=INK):
    ax.add_patch(FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle="round,pad=0,rounding_size=1.1",
        facecolor=fill, edgecolor=edge, linewidth=lw, zorder=3))
    ax.text(x, y, label, ha="center", va="center", fontsize=fontsize,
            color=color, zorder=4, weight=weight, linespacing=1.25)


def edge(ax, p0, p1, color=INK2, lw=0.9, rad=0.0, zorder=2, scale=6.5):
    """Activating edge: thin line, small arrowhead."""
    ax.add_patch(FancyArrowPatch(
        p0, p1, arrowstyle="-|>", color=color, linewidth=lw,
        shrinkA=1.5, shrinkB=1.5, mutation_scale=scale,
        connectionstyle=f"arc3,rad={rad}", zorder=zorder))


def inhibit(ax, p0, p1, color=INK, lw=1.0, zorder=5, tick=1.5):
    """Inhibitory edge: line plus a perpendicular bar at the target end.

    Drawn by hand rather than with arrowstyle='-[' so the bar sits square on
    the target and its size does not scale with the arrow machinery.
    """
    ax.add_patch(FancyArrowPatch(
        p0, p1, arrowstyle="-", color=color, linewidth=lw,
        shrinkA=1.5, shrinkB=0.0, zorder=zorder))
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    n = (dx * dx + dy * dy) ** 0.5 or 1.0
    px, py = -dy / n, dx / n
    ax.plot([p1[0] - px * tick, p1[0] + px * tick],
            [p1[1] - py * tick, p1[1] + py * tick],
            color=color, lw=lw, solid_capstyle="butt", zorder=zorder)


def fig1_network():
    fig, ax = plt.subplots(figsize=(7.2, 7.4))
    ax.set_xlim(0, 100)
    ax.set_ylim(-1, 100)
    ax.axis("off")

    CX = 56
    NW, NH = 30, 5.2
    IW, IH = 22, 4.8

    y_in, y_sens, y_syn, y_avail, y_thr = 95.0, 84.5, 74.0, 63.5, 53.0
    y_slog, y_fil, y_nad, y_lad, y_out = 43.0, 34.5, 26.0, 14.5, 3.4

    # ---------------- top input row ----------------
    for x, lab in ((24, "phage infection"), (48, "capsid epitope B1"),
                   (72, "capsid epitope B2")):
        node_box(ax, x, y_in, IW, IH, lab, fill="#f4f4f4")

    # ---------------- cascade ----------------
    node_box(ax, 45, y_sens, 19, NH, "ThsB1 active", edge=INK, lw=1.0)
    node_box(ax, 67, y_sens, 19, NH, "ThsB2 active", edge=INK, lw=1.0)
    node_box(ax, CX, y_syn, NW, NH, "signal synthesised", edge=INK, lw=1.0)
    node_box(ax, CX, y_avail, NW, NH, "signal available", edge=INK, lw=1.0)
    node_box(ax, CX, y_thr, NW, NH, "signal above threshold", edge=INK, lw=1.0)
    node_box(ax, CX, y_slog, NW, NH, "ThsA SLOG occupied")
    node_box(ax, CX, y_fil, NW, NH, "ThsA filament")
    node_box(ax, CX, y_nad, NW, NH, "ThsA NADase active")

    ax.add_patch(Rectangle((CX - 16.6, y_lad - 4.9), 33.2, 9.8, fill=False,
                           edgecolor=AXIS, linewidth=0.6,
                           linestyle=(0, (2.5, 2)), zorder=1))
    for dx, lab in ((-11, "NAD\nsufficient"), (0, "NAD\ndepleted"),
                    (11, "NAD past\nno return")):
        node_box(ax, CX + dx, y_lad, 10.0, 6.8, lab, fontsize=6.2)
    # Caption beside the ladder, not above it: above sits on the inbound arrow.
    ax.text(CX + 18.5, y_lad,
            "NAD$^+$ ladder\nL0 $\\rightarrow$ L1 $\\rightarrow$ L2 $\\rightarrow$ L3\nL3 is latched: absorbing",
            ha="left", va="center", fontsize=6.3, color=INK2, style="italic",
            linespacing=1.45)

    node_box(ax, CX - 16, y_out, 24, NH, "abort succeeds", fill=BLUE,
             edge=BLUE, color="#ffffff", fontsize=7.2, weight="bold")
    node_box(ax, CX + 16, y_out, 24, NH, "phage replicates", fill=ORANGE,
             edge=ORANGE, color="#ffffff", fontsize=7.2, weight="bold")

    # ---------------- edges ----------------
    edge(ax, (24, y_in - IH / 2), (45 - 4, y_sens + NH / 2), rad=-0.16)
    edge(ax, (24, y_in - IH / 2), (67 - 5, y_sens + NH / 2), rad=-0.26)
    edge(ax, (48, y_in - IH / 2), (45 + 3, y_sens + NH / 2), rad=0.10)
    edge(ax, (72, y_in - IH / 2), (67 + 4, y_sens + NH / 2), rad=0.10)

    edge(ax, (45, y_sens - NH / 2), (CX - 5, y_syn + NH / 2), rad=-0.10)
    edge(ax, (67, y_sens - NH / 2), (CX + 5, y_syn + NH / 2), rad=0.10)
    for y0, y1 in ((y_syn, y_avail), (y_avail, y_thr), (y_thr, y_slog),
                   (y_slog, y_fil), (y_fil, y_nad)):
        edge(ax, (CX, y0 - NH / 2), (CX, y1 + NH / 2))
    edge(ax, (CX, y_nad - NH / 2), (CX, y_lad + 4.9))
    edge(ax, (CX + 11, y_lad - 3.4), (CX - 16, y_out + NH / 2), rad=0.20)
    inhibit(ax, (CX - 16 + 12.2, y_out), (CX + 16 - 12.6, y_out),
            color=INK, lw=1.0, tick=1.5)

    # ---------------- counter-arm inputs, the interception points ----------
    IX = 14
    for y, lab, tag in ((y_syn, "Tad sensor blocker", "E06"),
                        (66.6, "signal sponge", "E08"),
                        (59.4, "signal glycosidase", "E09")):
        node_box(ax, IX, y, 23, IH, lab, fill="#f4f4f4")
        ax.text(IX + 11.5 + 1.6, y + 1.6, tag, fontsize=6.2, color=AQUA,
                weight="bold", ha="left", va="bottom", zorder=6)

    inhibit(ax, (IX + 11.5, y_syn), (CX - NW / 2, y_syn), color=AQUA, lw=1.7)
    inhibit(ax, (IX + 11.5, 66.6), (CX - NW / 2, y_avail + 1.5),
            color=AQUA, lw=1.7)
    inhibit(ax, (IX + 11.5, 59.4), (CX - NW / 2, y_avail - 1.5),
            color=AQUA, lw=1.7)

    # the degeneracy, called out beside the node where it happens
    ax.annotate(
        "E08 and E09 inhibit the SAME node.\nSponge and glycosidase are therefore\n"
        "topologically identical here, and no\nperturbation separates them.",
        xy=(CX + NW / 2, y_avail), xycoords="data",
        xytext=(74.5, y_avail + 6.0), textcoords="data",
        fontsize=6.2, color=AQUA, ha="left", va="top", linespacing=1.4,
        arrowprops=dict(arrowstyle="-", color=AQUA, lw=0.7,
                        connectionstyle="arc3,rad=-0.3"))

    # ---------------- architecture callout ----------------
    ax.add_patch(FancyBboxPatch((78.0, 74.0), 21.0, 17.2,
                                boxstyle="round,pad=0,rounding_size=1.2",
                                facecolor="#fafafa", edgecolor=AXIS,
                                linewidth=0.7, zorder=3))
    ax.text(88.5, 89.8, "the one rule that differs", fontsize=6.5,
            weight="bold", color=INK, ha="center", va="top", zorder=4)
    ax.text(88.5, 86.9,
            "parallel_OR\nThsB1 $\\vee$ ThsB2\n\n"
            "hierarchical_AND\nThsB1 $\\wedge$ ThsB2,\nThsB2 $\\leftarrow$ ThsB1",
            fontsize=6.0, color=INK2, ha="center", va="top",
            linespacing=1.35, zorder=4)

    # ---------------- legend ----------------
    ax.add_patch(FancyBboxPatch((2.0, 4.6), 30.0, 13.2,
                                boxstyle="round,pad=0,rounding_size=1.2",
                                facecolor="#fafafa", edgecolor=AXIS,
                                linewidth=0.7, zorder=3))
    ax.text(3.6, 16.3, "19 nodes, 19 edges", fontsize=6.7, weight="bold",
            color=INK, va="top", zorder=4)
    specs = [("activating", INK2, False, 0.9),
             ("inhibiting", INK, True, 1.0),
             ("phage interception point", AQUA, True, 1.7)]
    for i, (txt, col, inh, lw) in enumerate(specs):
        yy = 12.7 - i * 2.8
        if inh:
            inhibit(ax, (4.0, yy), (9.0, yy), color=col, lw=lw, zorder=6,
                    tick=1.1)
        else:
            edge(ax, (4.0, yy), (9.4, yy), color=col, lw=lw, zorder=6)
        ax.text(10.6, yy, txt, fontsize=6.2, color=INK2, va="center",
                zorder=4)

    ax.set_title("Type I Thoeris: the curated single-cell network",
                 fontsize=9.5, weight="bold", color=INK, pad=4, loc="left",
                 x=0.0)
    fig.text(0.0, -0.012,
             "Six free inputs (grey) drive a linear sensor $\\rightarrow$ signal $\\rightarrow$ effector $\\rightarrow$ NAD$^+$ cascade to two mutually exclusive fates. The three phage counter-arms\n"
             "intercept at only two distinct targets, which is the origin of every asymmetry reported below.",
             fontsize=6.4, color=INK2, ha="left", va="top", linespacing=1.45)
    save(fig, "fig1_network")


# ===========================================================================
# Figure 2 - outcome across environments
# ===========================================================================

def fig2_environments():
    occ = pd.read_csv(os.path.join(RESULTS, "attractor_occupancy.csv"))
    arms_order = ["none", "sensor_blocker", "sponge", "glycosidase",
                  "sensor_blocker|sponge", "sensor_blocker|glycosidase",
                  "sponge|glycosidase", "sensor_blocker|sponge|glycosidase"]
    arms_label = ["no counter-arm", "sensor blocker", "sponge", "glycosidase",
                  "blocker + sponge", "blocker + glycosidase",
                  "sponge + glycosidase", "all three"]
    ep_label = ["neither", "B1", "B2", "B1 + B2"]

    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.9), sharey=True)
    for ax, arch in zip(axes, ["parallel_OR", "hierarchical_AND"]):
        g = occ[(occ.architecture == arch) & (occ.infection == 1)]
        lut = {int(r.env_code): float(r.abort_resting) for _, r in g.iterrows()}
        for ri, arms in enumerate(arms_order):
            for ci in range(4):
                b1, b2 = ci in (1, 3), ci in (2, 3)
                code = 1 | (int(b1) << 1) | (int(b2) << 2)
                code |= (int("sensor_blocker" in arms) << 3)
                code |= (int("sponge" in arms) << 4)
                code |= (int("glycosidase" in arms) << 5)
                if arms == "none":
                    code = 1 | (int(b1) << 1) | (int(b2) << 2)
                ab = lut.get(code, 0.0)
                col = BLUE if ab >= 0.5 else ORANGE
                mark = "abort" if ab >= 0.5 else "phage"
                ax.add_patch(Rectangle((ci + 0.06, ri + 0.06), 0.88, 0.88,
                                       facecolor=col, edgecolor=SURF,
                                       linewidth=1.2))
                ax.text(ci + 0.5, ri + 0.5, mark, ha="center", va="center",
                        fontsize=6.0, color="#ffffff", weight="bold")
        ax.set_xlim(0, 4)
        ax.set_ylim(0, 8)
        ax.set_xticks([i + 0.5 for i in range(4)])
        ax.set_xticklabels(ep_label, fontsize=7)
        ax.set_yticks([i + 0.5 for i in range(8)])
        ax.set_xlabel("capsid epitope carried by the phage", fontsize=7.5)
        ax.invert_yaxis()
        ax.set_title(arch, fontsize=8.5, weight="bold", color=INK, pad=4)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.tick_params(length=0)
    axes[0].set_yticklabels(arms_label, fontsize=7)
    axes[0].set_ylabel("phage counter-arms present", fontsize=7.5)

    handles = [Rectangle((0, 0), 1, 1, facecolor=BLUE, edgecolor="none"),
               Rectangle((0, 0), 1, 1, facecolor=ORANGE, edgecolor="none")]
    # Below the panels: at the top it collides with the suptitle.
    fig.legend(handles, ["abort succeeds — defence wins",
                         "phage replicates — defence fails"],
               loc="upper center", bbox_to_anchor=(0.5, -0.035), ncol=2,
               frameon=False, fontsize=7, handlelength=1.1,
               handleheight=1.0, columnspacing=2.2, labelcolor=INK2)

    fig.suptitle("Defence succeeds only when the phage carries no counter-arm",
                 fontsize=9.5, weight="bold", color=INK, x=0.012, ha="left",
                 y=1.045)
    fig.text(0.012, 0.985,
             "Outcome from a resting cell in each of the 32 infected environments. Occupancy is 0 or 1 everywhere, so each cell is a definite fate.",
             fontsize=6.6, color=INK2, ha="left", va="top")
    fig.text(0.012, -0.125,
             "Blue = the cell aborts (defence wins); orange = the phage replicates. 3/32 environments are defended under parallel_OR, 2/32 under hierarchical_AND;\n"
             "all of them carry no counter-arm. The single differing cell is B2-only with no counter-arm: under hierarchical wiring ThsB2 has no specificity of its own.\n"
             "The 32 uninfected environments are omitted: all reach neither fate under both architectures.",
             fontsize=6.4, color=INK2, ha="left", va="top", linespacing=1.45)
    save(fig, "fig2_environments")


# ===========================================================================
# Figure 3 - counter-arm specificity  (the headline)
# ===========================================================================

def fig3_specificity():
    rank = pd.read_csv(os.path.join(RESULTS, "perturbations_ranked.csv"))
    arms = ["rescues_sensor_blocker", "rescues_sponge", "rescues_glycosidase"]
    arm_lab = ["sensor\nblocker", "sponge", "glyco-\nsidase"]

    order, seen = [], set()
    for arch in ["parallel_OR", "hierarchical_AND"]:
        s = rank[(rank.architecture == arch) & (rank.order == 1)]
        s = s[s.environments_flipped > 0].sort_values(
            "environments_flipped", ascending=False)
        for p in s.perturbation:
            if p not in seen:
                seen.add(p)
                order.append(p)
    order = sorted(order, key=lambda p: -int(
        rank[(rank.architecture == "hierarchical_AND")
             & (rank.perturbation == p)].environments_flipped.iloc[0]))

    # The right panel carries the tier brackets, so it needs proportionally
    # more width: otherwise its data units compress and the axis labels collide.
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 4.5), sharey=True,
                             gridspec_kw={"wspace": 0.28,
                                          "width_ratios": [1.0, 1.35]})
    for ax, arch in zip(axes, ["parallel_OR", "hierarchical_AND"]):
        s = rank[(rank.architecture == arch) & (rank.order == 1)]
        s = s.set_index("perturbation")
        for ri, pert in enumerate(order):
            r = s.loc[pert]
            for ci, a in enumerate(arms):
                on = bool(r[a])
                ax.add_patch(Rectangle((ci + 0.06, ri + 0.08), 0.88, 0.84,
                                       facecolor=BLUE if on else FILL_OFF,
                                       edgecolor=SURF, linewidth=1.2))
                ax.text(ci + 0.5, ri + 0.5, "yes" if on else "·",
                        ha="center", va="center", fontsize=6.0,
                        color="#ffffff" if on else "#9c9c9c",
                        weight="bold" if on else "normal")
            n = int(r.environments_flipped)
            ax.barh(ri + 0.5, n / 32 * 2.6, left=3.25, height=0.52,
                    color=ORD[1], edgecolor="none", zorder=2)
            ax.text(3.25 + n / 32 * 2.6 + 0.08, ri + 0.5, str(n),
                    va="center", ha="left", fontsize=6.4, color=INK,
                    weight="bold")
        ax.set_xlim(0, 8.9 if arch == "hierarchical_AND" else 6.6)
        ax.set_ylim(0, len(order))
        ax.set_xticks([i + 0.5 for i in range(3)] + [3.25 + 1.3])
        ax.set_xticklabels(arm_lab + ["environments\nflipped (of 32)"],
                           fontsize=6.5)
        ax.invert_yaxis()
        ax.set_title(arch, fontsize=8.5, weight="bold", color=INK, pad=4)
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.tick_params(length=0)

    axes[0].set_yticks([i + 0.5 for i in range(len(order))])
    axes[0].set_yticklabels([p.replace("=", " = ") for p in order],
                            fontsize=6.8)

    # Tier brackets go to the RIGHT of the second panel, inside its own axes.
    # Placing them left of the first panel collides with the row labels, whose
    # width is not knowable before layout.
    tiers = [(0, 7, "at or below the signal pool:\nrescues all three arms"),
             (7, 8, "signal synthesis:\nsensor blocker only"),
             (8, len(order), "sensors:\nrescues nothing")]
    for y0, y1, lab in tiers:
        axes[1].plot([7.25, 7.25], [y0 + 0.12, y1 - 0.12], color=AQUA,
                     lw=1.8, solid_capstyle="butt")
        axes[1].text(7.45, (y0 + y1) / 2, lab, ha="left", va="center",
                     fontsize=6.0, color=AQUA, weight="bold",
                     linespacing=1.3)

    fig.suptitle("Where a perturbation acts decides which counter-arms it rescues",
                 fontsize=9.5, weight="bold", color=INK, x=0.012, ha="left",
                 y=1.055)
    fig.text(0.012, 0.995,
             "Every single perturbation that flips at least one environment. Knockouts are omitted: all 13 flip nothing.",
             fontsize=6.6, color=INK2, ha="left", va="top")
    fig.text(0.012, -0.075,
             "The sponge and glycosidase columns are identical in every row, under both architectures. That is not a result: both inhibit signal_available, so the model\n"
             "cannot distinguish them (Fig. 1). Note ThsB2 = ON, which rescues one environment under parallel_OR and none under hierarchical_AND, where the second\n"
             "paralog carries no specificity of its own.",
             fontsize=6.4, color=INK2, ha="left", va="top", linespacing=1.45)
    save(fig, "fig3_specificity")


# ===========================================================================
# Figure 4 - validation summary
# ===========================================================================

def fig4_validation():
    val = pd.read_csv(os.path.join(RESULTS, "validation.csv"))
    archs = ["parallel_OR", "hierarchical_AND"]
    vcol = {"match": BLUE, "MISMATCH": ORANGE, "untestable": FILL_OFF}
    vmark = {"match": "match", "MISMATCH": "MISMATCH", "untestable": "n/a"}

    obs = list(dict.fromkeys(val.observation))
    combi = [o for o in obs if o.startswith("COMBINATORIAL SENSOR")]
    other = [o for o in obs if not o.startswith("COMBINATORIAL SENSOR")]
    ordered = combi + other

    fig = plt.figure(figsize=(7.2, 6.6))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.0, 2.5],
                          height_ratios=[1.0, 3.0], wspace=0.06, hspace=0.10)
    axb = fig.add_subplot(gs[0, 0])      # compact, top-left
    axm = fig.add_subplot(gs[:, 1])
    axk = fig.add_subplot(gs[1, 0])      # key, in the space below panel A
    axk.axis("off")

    # ---- panel A: verdict totals ----
    for i, arch in enumerate(archs):
        g = val[val.architecture == arch]
        left = 0
        for v in ["match", "MISMATCH", "untestable"]:
            n = int((g.verdict == v).sum())
            if not n:
                continue
            axb.barh(i, n, left=left, height=0.46, color=vcol[v],
                     edgecolor=SURF, linewidth=1.4)
            axb.text(left + n / 2, i, str(n), ha="center", va="center",
                     fontsize=7.2, weight="bold",
                     color="#ffffff" if v != "untestable" else INK2)
            left += n
    axb.set_yticks(range(2))
    axb.set_yticklabels(archs, fontsize=7.5)
    axb.set_xlim(0, 20)
    axb.set_xlabel("validation rows", fontsize=7.5)
    axb.invert_yaxis()
    axb.set_title("verdict totals", fontsize=8, weight="bold", pad=4)
    for s in ("top", "right", "left"):
        axb.spines[s].set_visible(False)
    axb.tick_params(length=0)
    axb.grid(axis="x", color=GRID, lw=0.6)
    axb.set_axisbelow(True)

    # ---- panel B: row x architecture matrix ----
    lut = {(r.observation, r.architecture): r.verdict for _, r in val.iterrows()}
    for ri, o in enumerate(ordered):
        for ci, arch in enumerate(archs):
            v = lut.get((o, arch))
            if v is None:
                continue
            axm.add_patch(Rectangle((ci + 0.04, ri + 0.08), 0.92, 0.84,
                                    facecolor=vcol[v], edgecolor=SURF,
                                    linewidth=1.2))
            axm.text(ci + 0.5, ri + 0.5, vmark[v], ha="center", va="center",
                     fontsize=6.0, weight="bold" if v != "untestable" else "normal",
                     color="#ffffff" if v != "untestable" else "#9c9c9c")
    # Extra room on the left INSIDE the axes, so the group brackets cannot
    # collide with the neighbouring panel.
    axm.set_xlim(-0.40, 2)
    axm.set_ylim(0, len(ordered))
    axm.set_xticks([0.5, 1.5])
    axm.set_xticklabels(archs, fontsize=7.5)
    axm.xaxis.set_ticks_position("top")
    axm.set_yticks([i + 0.5 for i in range(len(ordered))])
    labs = [(o[:58] + "…") if len(o) > 58 else o for o in ordered]
    axm.set_yticklabels(labs, fontsize=6.0)
    axm.invert_yaxis()
    for s in axm.spines.values():
        s.set_visible(False)
    axm.tick_params(length=0)
    axm.yaxis.set_ticks_position("right")

    axm.plot([-0.12, -0.12], [0.1, len(combi) - 0.1], color=AQUA, lw=1.8,
             solid_capstyle="butt")
    axm.text(-0.21, len(combi) / 2, "combinatorial sensor rows", rotation=90,
             ha="center", va="center", fontsize=6.3, color=AQUA,
             weight="bold")
    axm.plot([-0.12, -0.12], [len(combi) + 0.1, len(ordered) - 0.1],
             color=AXIS, lw=1.8, solid_capstyle="butt")
    axm.text(-0.21, (len(combi) + len(ordered)) / 2,
             "all other rows", rotation=90, ha="center", va="center",
             fontsize=6.3, color=INK2)

    # key (legend) - the cells are directly labelled too, so identity never
    # rests on colour alone
    axk.set_xlim(0, 1)
    axk.set_ylim(0, 1)
    axk.text(0.02, 0.97, "verdict", fontsize=7.2, weight="bold", color=INK,
             va="top")
    for i, (v, lab) in enumerate([
            ("match", "model agrees with the\npublished observation"),
            ("MISMATCH", "model disagrees"),
            ("untestable", "outside what a Boolean\nmodel can represent")]):
        yy = 0.86 - i * 0.145
        axk.add_patch(Rectangle((0.02, yy - 0.045), 0.085, 0.062,
                                facecolor=vcol[v], edgecolor=AXIS,
                                linewidth=0.5, transform=axk.transAxes))
        axk.text(0.13, yy - 0.014, f"{vmark[v]}  —  {lab}", fontsize=6.3,
                 color=INK2, va="center", linespacing=1.35)

    fig.suptitle("Each architecture fails exactly the dataset supporting the other",
                 fontsize=9.5, weight="bold", color=INK, x=0.012, ha="left",
                 y=1.005)
    fig.text(0.012, 0.962,
             "40 validation rows, 20 per architecture, from 8 sources.",
             fontsize=6.6, color=INK2, ha="left", va="top")
    fig.text(0.012, -0.045,
             "Every mismatch is a combinatorial sensor row; no row testing the signal layer, the effector cascade, the NAD$^+$ ladder or the counter-arms fails under either\n"
             "architecture. The two untestable rows are the two things the model deliberately does not represent: quantitative cooperativity, and post-effector NAD$^+$\n"
             "regeneration, the counter-arm dropped during curation. No rule was changed in response to any of these outcomes.",
             fontsize=6.4, color=INK2, ha="left", va="top", linespacing=1.45)
    save(fig, "fig4_validation")


def main():
    print(f"writing publication figures to {os.path.relpath(FIGDIR, HERE)}/")
    fig1_network()
    fig2_environments()
    fig3_specificity()
    fig4_validation()
    print("done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
