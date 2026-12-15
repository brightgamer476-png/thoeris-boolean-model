#!/usr/bin/env python3
"""
All figures.

  fig1_network.png        the curated network, laid out by layer, with the
                          three phage interception points marked
  fig2_attractor_landscape.png  abort occupancy per environment, both
                          architectures, grouped by counter-arm set
  fig3_perturbation_heatmap.png  single perturbations against environments
  fig4_counter_arm_specificity.png  the headline result

Run after 01, 02 and 03.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt          # noqa: E402
import networkx as nx                    # noqa: E402
import numpy as np                       # noqa: E402
import pandas as pd                      # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from model import rules as R             # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(HERE, "results")
PHASE1 = os.path.join(HERE, "phase1")
os.makedirs(RESULTS, exist_ok=True)

LAYER_Y = {"input": 5, "sensor": 4, "signal": 3,
           "effector": 2, "metabolic": 1, "output": 0}
LAYER_COL = {"input": "#9aa0a6", "sensor": "#4c8bf5", "signal": "#34a853",
             "effector": "#fbbc04", "metabolic": "#ea4335", "output": "#8430ce"}


def fig_network():
    edges = pd.read_csv(os.path.join(PHASE1, "edges.csv"))
    nodes = pd.read_csv(os.path.join(PHASE1, "nodes.csv"))
    layer = dict(zip(nodes.node_id, nodes.layer))

    g = nx.DiGraph()
    for _, r in nodes.iterrows():
        g.add_node(r.node_id, layer=r.layer)
    for _, e in edges.iterrows():
        g.add_edge(e.source_node, e.target_node, sign=e.sign,
                   conf=e.confidence, eid=e.edge_id)

    # explicit left-to-right order per layer so the cascade reads in sequence;
    # alphabetical order scrambles it (threshold would precede availability)
    ROW = {
        "input": ["capsid_epitope_B1", "capsid_epitope_B2", "phage_infection",
                  "tad_sensor_blocker", "signal_sponge", "signal_glycosidase"],
        "sensor": ["ThsB1_active", "ThsB2_active"],
        "signal": ["signal_synthesised", "signal_available",
                   "signal_above_threshold"],
        "effector": ["ThsA_SLOG_occupied", "ThsA_filament",
                     "ThsA_NADase_active"],
        "metabolic": ["NAD_sufficient", "NAD_depleted", "NAD_past_no_return"],
        "output": ["abort_succeeds", "phage_replicates"],
    }
    assert sorted(sum(ROW.values(), [])) == sorted(g.nodes), "ROW out of sync"
    pos = {}
    for lay, ns in ROW.items():
        for i, n in enumerate(ns):
            pos[n] = (1.5 * (i - (len(ns) - 1) / 2.0), LAYER_Y[lay])

    fig, ax = plt.subplots(figsize=(13, 9))
    for u, v, d in g.edges(data=True):
        act = d["sign"] == "activating"
        ax.annotate("", xy=pos[v], xytext=pos[u],
                    arrowprops=dict(
                        arrowstyle="-|>" if act else "-[",
                        color="#333333" if act else "#c0392b",
                        lw=2.4 if d["conf"] == "high" else 1.3,
                        ls="-" if d["conf"] != "low" else ":",
                        shrinkA=22, shrinkB=22,
                        connectionstyle="arc3,rad=0.08"))
    for n, (x, y) in pos.items():
        ax.scatter([x], [y], s=2100, c=LAYER_COL[layer[n]],
                   edgecolors="black", zorder=3, alpha=.92)
        ax.text(x, y, n.replace("_", "\n"), ha="center", va="center",
                fontsize=6.4, zorder=4, weight="bold")

    for lay, y in LAYER_Y.items():
        ax.text(-4.9, y, lay.upper(), fontsize=10, weight="bold",
                color=LAYER_COL[lay], va="center")

    ax.set_title("Type I Thoeris — curated network\n"
                 "red blunt arrows = inhibition (the three phage interception "
                 "points)   ·   dotted = low-confidence edge",
                 fontsize=12)
    ax.axis("off")
    ax.set_xlim(-5.4, 4.2)
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, "fig1_network.png"), dpi=160)
    plt.close(fig)


def fig_landscape():
    occ = pd.read_csv(os.path.join(RESULTS, "attractor_occupancy.csv"))
    inf = occ[occ.infection == 1]

    fig, axes = plt.subplots(1, 2, figsize=(15, 6), sharey=True)
    for ax, arch in zip(axes, R.ARCHITECTURES):
        d = inf[inf.architecture == arch].sort_values(
            ["n_counter_arms", "counter_arms", "env_code"])
        colours = ["#2e7d32" if v >= .5 else "#c62828" for v in d.abort_resting]
        ax.bar(range(len(d)), d.abort_resting, color=colours)
        ax.set_xticks(range(len(d)))
        ax.set_xticklabels(
            [f"{c}" for c in d.counter_arms.str.replace("sensor_blocker", "blk")
             .str.replace("glycosidase", "gly").str.replace("sponge", "spg")],
            rotation=90, fontsize=6)
        ax.axhline(.5, ls="--", c="k", lw=1)
        ax.set_title(f"{arch}\n{int((d.abort_resting>=.5).sum())}/{len(d)} "
                     f"infected environments defended")
        ax.set_xlabel("infected environments, grouped by counter-arm set")
    axes[0].set_ylabel("abort occupancy from a resting cell")
    fig.suptitle("Attractor landscape — defence succeeds only when the phage "
                 "carries no counter-arm at all", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, "fig2_attractor_landscape.png"), dpi=160)
    plt.close(fig)


def fig_heatmap():
    d = pd.read_csv(os.path.join(RESULTS, "perturbation_by_environment.csv"))
    d = d[(d.order == 1) & (d.infection == 1)]

    # one row order shared by both panels, so the shared y-axis is truthful
    row_order = sorted(d.perturbation.unique())
    fig, axes = plt.subplots(1, 2, figsize=(17, 8), sharey=True)
    for ax, arch in zip(axes, R.ARCHITECTURES):
        sub = d[d.architecture == arch]
        piv = (sub.pivot_table(index="perturbation", columns="env_code",
                               values="flip", aggfunc="first")
               .reindex(row_order).astype(float))
        envs = sub.drop_duplicates("env_code").set_index("env_code")
        piv = piv[sorted(piv.columns,
                         key=lambda c: (envs.loc[c, "counter_arms"], c))]
        ax.imshow(piv.values, aspect="auto", cmap="Greens", vmin=0, vmax=1)
        ax.set_yticks(range(len(piv.index)))
        ax.set_yticklabels(piv.index, fontsize=7)
        ax.set_xticks(range(len(piv.columns)))
        ax.set_xticklabels(
            [envs.loc[c, "counter_arms"].replace("sensor_blocker", "blk")
             .replace("glycosidase", "gly").replace("sponge", "spg")
             for c in piv.columns], rotation=90, fontsize=6)
        ax.set_title(f"{arch}")
        ax.set_xlabel("infected environment (counter-arm set)")
    fig.suptitle("Single-perturbation flip map — green = this perturbation "
                 "flips that environment from phage-wins to abort", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, "fig3_perturbation_heatmap.png"), dpi=160)
    plt.close(fig)


def fig_specificity():
    r = pd.read_csv(os.path.join(RESULTS, "perturbations_ranked.csv"))
    arms = ["sensor_blocker", "sponge", "glycosidase"]

    # common row order across both panels: any single perturbation that flips
    # at least one environment under EITHER architecture
    singles = r[r.order == 1]
    keep = sorted(singles[singles.environments_flipped > 0].perturbation.unique())
    ref = (singles[singles.architecture == R.ARCHITECTURES[0]]
           .set_index("perturbation").reindex(keep))
    keep = list(ref.sort_values("environments_flipped").index)

    fig, axes = plt.subplots(1, 2, figsize=(15, 6), sharey=True)
    for ax, arch in zip(axes, R.ARCHITECTURES):
        s = (singles[singles.architecture == arch]
             .set_index("perturbation").reindex(keep))
        mat = s[[f"rescues_{a}" for a in arms]].fillna(False).astype(int).values
        ax.imshow(mat, aspect="auto", cmap="Blues", vmin=0, vmax=1)
        ax.set_yticks(range(len(s)))
        ax.set_yticklabels(list(s.index), fontsize=8)
        # per-panel flip counts go INSIDE the panel: they differ between
        # architectures and a shared y-axis cannot carry both honestly
        for i, n in enumerate(s.environments_flipped.fillna(0)):
            ax.text(2.62, i, f"{int(n)} env", va="center", fontsize=7.5,
                    color="#444444")
        ax.set_xlim(-0.5, 3.3)
        ax.set_xticks(range(3))
        ax.set_xticklabels(arms, rotation=20, fontsize=9)
        ax.set_title(arch)
        for i in range(mat.shape[0]):
            for j in range(mat.shape[1]):
                ax.text(j, i, "Y" if mat[i, j] else "·", ha="center",
                        va="center", fontsize=9,
                        color="white" if mat[i, j] else "#888888")
    fig.suptitle("Counter-arm specificity of single perturbations "
                 "(number of environments flipped in brackets)\n"
                 "sponge and glycosidase columns are identical in every row — "
                 "the model cannot distinguish them", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, "fig4_counter_arm_specificity.png"), dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    fig_network()
    fig_landscape()
    fig_heatmap()
    fig_specificity()
    for f in sorted(os.listdir(RESULTS)):
        if f.endswith(".png"):
            print("wrote results/" + f)
