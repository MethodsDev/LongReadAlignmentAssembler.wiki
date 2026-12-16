#!/usr/bin/env python3
"""LRAA single-cell workflow figure for the wiki (LRAA-singlecell.wdl, cluster-guided mode)."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Polygon

OUT = sys.argv[1] if len(sys.argv) > 1 else "LRAA_single_cell_workflow.png"

ORANGE = "#F2CDA0"
EDGE = "#3a3f4b"
FS = 13.5

fig = plt.figure(figsize=(15, 12), dpi=150)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 150)
ax.set_ylim(0, 120)
ax.axis("off")


def box(x, y, w, h, text, fc="white", bold=False, fs=FS, dashed=False):
    """x,y = centre"""
    p = FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                       boxstyle="round,pad=0.25,rounding_size=0.8",
                       fc=fc, ec=EDGE, lw=1.6, ls="--" if dashed else "-", zorder=3)
    ax.add_patch(p)
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, zorder=4,
            fontweight="bold" if bold else "normal", linespacing=1.25)
    return (x, y, w, h)


def arrow(x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=EDGE, lw=1.6,
                                shrinkA=0, shrinkB=0, mutation_scale=14), zorder=2)


def elbow(x1, y1, x2, y2, ymid=None):
    """vertical-horizontal-vertical connector ending in an arrow"""
    if ymid is None:
        ymid = (y1 + y2) / 2
    ax.plot([x1, x1, x2], [y1, ymid, ymid], color=EDGE, lw=1.6, zorder=2)
    arrow(x2, ymid, x2, y2)


def top(b):
    return b[1] + b[3] / 2 + 0.25


def bot(b):
    return b[1] - b[3] / 2 - 0.25


# ---------------- left column: the whole workflow ----------------
LX, LW = 21, 39
L = []
L.append(box(LX, 112, LW, 6, "Cell-barcoded, aligned long reads\n(CB / UMI tags in the BAM)"))
L.append(box(LX, 99, LW, 6, "LRAA isoform ID and quant,\nall cells pooled (pseudobulk)"))
L.append(box(LX, 86, LW, 6, "Cell x gene / isoform / splice-pattern\nexpression matrices"))
L.append(box(LX, 73, LW, 6, "[Optional] remove empty droplets\n(DropletUtils emptyDrops)"))
L.append(box(LX, 60, LW, 6, "Cell clusters defined\n(Seurat)"))
CG = box(LX, 45, LW, 8, "LRAA\ncell cluster-guided\nisoform ID and quant", fc=ORANGE, bold=True, fs=FS + 1)
L.append(CG)
L.append(box(LX, 29, LW, 8, "Isoform structures (GTF),\ncell expression matrices,\nper-cluster pseudobulk expression"))
L.append(box(LX, 15, LW, 6, "[Optional] reference gene symbols\nfor isoforms and matrices", bold=True))
for a, b in zip(L[:-1], L[1:]):
    arrow(LX, bot(a), LX, top(b))

ax.text(LX, 4.5, "'basic' mode stops after clustering:\nthe pooled results are the final results",
        ha="center", va="center", fontsize=FS - 1, style="italic", color="#444")

# ---------------- right panel: the cluster-guided stage ----------------
PX0, PX1, PY0, PY1 = 50, 148, 3, 118
ax.add_patch(Rectangle((PX0, PY0), PX1 - PX0, PY1 - PY0, fc=ORANGE, ec="#999", lw=1.2, zorder=0))
# zoom lines from the orange box on the left to the panel
ax.plot([LX + LW / 2 + 0.25, PX0], [CG[1] + CG[3] / 2, PY1], color="black", lw=1.3, zorder=1)
ax.plot([LX + LW / 2 + 0.25, PX0], [CG[1] - CG[3] / 2, PY0], color="black", lw=1.3, zorder=1)

CX = (PX0 + PX1) / 2
i1 = box(70, 110, 26, 6, "Cell-barcoded,\naligned long reads")
i2 = box(99, 110, 22, 6, "Cell cluster\nassignments")
i3 = box(133, 110, 26, 6, "Pooled isoforms (GTF)\nfrom the first LRAA run")

part = box(84, 95, 50, 6, "Partition reads by cell cluster\n(clusters with >= 50 cells)")
elbow(70, bot(i1), 76, top(part), 102.5)
elbow(99, bot(i2), 92, top(part), 102.5)

cols = [62, 79, 96, 113]
labs = ["A", "B", "C", "... Z"]
ids = []
for cx, lab in zip(cols, labs):
    ids.append(box(cx, 78, 14, 9, f"LRAA\nisoform ID\ncluster {lab}"))
    elbow(84 if cx in (79, 96) else (66 if cx == 62 else 102), bot(part), cx, top(ids[-1]), 87.5)

# the pooled GTF guides every per-cluster run (dashed) and joins the merge (solid)
gx = 135
ax.plot([gx, gx], [bot(i3), 61 + 3.25], color=EDGE, lw=1.6, zorder=2)
arrow(gx, 64.5, gx, 63.25)
GY = 85.2
ax.plot([cols[0] - 3, gx], [GY, GY], color="#8a5a1c", lw=1.5, ls="--", zorder=2)
for cx in cols:
    ax.annotate("", xy=(cx - 3, 78 + 4.75), xytext=(cx - 3, GY),
                arrowprops=dict(arrowstyle="-|>", color="#8a5a1c", lw=1.4, ls="--",
                                shrinkA=0, shrinkB=0, mutation_scale=12), zorder=2)
ax.text(gx + 1.2, 85.2, "guides each\ncluster's run", ha="left", va="center",
        fontsize=FS - 1.5, style="italic", color="#8a5a1c")

merge = box(99, 60, 86, 6, "LRAA merge: consolidate isoform structures\n(all clusters' GTFs + the pooled GTF)")
for i, cx in enumerate(cols):
    arrow(cx, bot(ids[i]), cx, top(merge))

quant = box(99, 43, 86, 8, "LRAA quant-only, ONE pooled run over all cells\n"
            "on the merged isoforms (one EM; each read keeps its cell barcode)")
arrow(99, bot(merge), 99, top(quant))

o1 = box(66, 22, 26, 10, "Final isoform\nstructures\n(GTF)")
o2 = box(99, 22, 30, 10, "Single-cell matrices\n(gene / isoform /\nsplice pattern)")
o3 = box(132, 22, 26, 10, "Per-cluster\npseudobulk\n(sum of the\ncluster's cells)")
for o in (o1, o2, o3):
    elbow(99, bot(quant), o[0], top(o), 32)

ax.text(CX, 8, "Cells of clusters below 50 cells, and barcodes in no cluster, are in the pooled run and the matrices;\n"
        "only clustered cells enter a pseudobulk.",
        ha="center", va="center", fontsize=FS - 1.5, style="italic", color="#333")

fig.savefig(OUT, dpi=150, facecolor="white")
print("wrote", OUT)
