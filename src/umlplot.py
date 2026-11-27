"""Невеликі утиліти для малювання UML Use Case та Sequence діаграм у PDF (matplotlib)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Rectangle, FancyArrowPatch

plt.rcParams["font.family"] = "DejaVu Sans"


def _actor(ax, x, y, name, s=1.0):
    ax.add_patch(plt.Circle((x, y + 0.55 * s), 0.13 * s, fill=False, lw=1.5))
    ax.plot([x, x], [y + 0.42 * s, y + 0.05 * s], "k", lw=1.5)
    ax.plot([x - 0.22 * s, x + 0.22 * s], [y + 0.32 * s, y + 0.32 * s], "k", lw=1.5)
    ax.plot([x, x - 0.18 * s], [y + 0.05 * s, y - 0.25 * s], "k", lw=1.5)
    ax.plot([x, x + 0.18 * s], [y + 0.05 * s, y - 0.25 * s], "k", lw=1.5)
    ax.text(x, y - 0.42 * s, name, ha="center", va="top", fontsize=10, fontweight="bold")


def use_case(path, title, system, actors, cases, links, rels=(), size=(12, 8), sys_box=None):
    """actors: {id: (x, y, name)}; cases: {id: (x, y, text, w)}; links: [(actor, case)];
    rels: [(from_case, to_case, '<<include>>'|'<<extend>>')]; generalisation: ('gen', a, b)"""
    fig, ax = plt.subplots(figsize=size)
    ax.set_xlim(0, size[0]); ax.set_ylim(0, size[1]); ax.axis("off")
    ax.set_title(title, fontsize=14, fontweight="bold")
    if sys_box is None:
        sys_box = (2.5, 0.4, size[0] - 5, size[1] - 1.0)
    bx, by, bw, bh = sys_box
    ax.add_patch(Rectangle((bx, by), bw, bh, fill=False, lw=1.5))
    ax.text(bx + bw / 2, by + bh - 0.25, system, ha="center", va="top", fontsize=12, fontweight="bold")
    for aid, (x, y, name) in actors.items():
        _actor(ax, x, y, name)
    for cid, (x, y, text, w) in cases.items():
        ax.add_patch(Ellipse((x, y), w, 0.75, fill=True, fc="#FFFBEA", ec="black", lw=1.3))
        ax.text(x, y, text, ha="center", va="center", fontsize=9.5, wrap=True)
    for a, c in links:
        ax_, ay_, _ = actors[a]
        cx, cy, _, w = cases[c]
        sx = ax_ + (0.3 if cx > ax_ else -0.3)
        ex = cx - w / 2 if cx > ax_ else cx + w / 2
        ax.plot([sx, ex], [ay_ + 0.2, cy], "k", lw=1)
    for r in rels:
        if r[0] == "gen":  # generalisation between actors
            _, child, parent = r
            x1, y1, _ = actors[child]; x2, y2, _ = actors[parent]
            ax.add_patch(FancyArrowPatch((x1, y1 + 0.75), (x2, y2 - 0.6), arrowstyle="-|>,head_width=6,head_length=10",
                                         mutation_scale=1, lw=1.2, fc="white"))
            continue
        f, t, label = r
        fx, fy, _, fw = cases[f]; tx, ty, _, tw = cases[t]
        arr = FancyArrowPatch((fx, fy - 0.38 if ty < fy else fy + 0.38), (tx, ty + 0.38 if ty < fy else ty - 0.38),
                              arrowstyle="->", mutation_scale=14, lw=1, ls="--")
        ax.add_patch(arr)
        ax.text((fx + tx) / 2 + 0.1, (fy + ty) / 2, label, fontsize=8.5, style="italic", color="#333")
    fig.tight_layout(); fig.savefig(path); plt.close(fig)


def sequence(path, title, participants, messages, width=None, frames=(), notes=()):
    """participants: [(id, label, kind)] kind in {'actor','object','db'};
    messages: [(from, to, text, kind)] kind: 'sync'|'return'|'async'|'self'
    frames: [(label, cond, first_msg_idx, last_msg_idx, else_idx_or_None, else_cond)]"""
    n = len(participants)
    width = width or max(10, 2.6 * n)
    step = 0.62
    height = 2.2 + step * (len(messages) + 1)
    fig, ax = plt.subplots(figsize=(width, height))
    ax.set_xlim(0, width); ax.set_ylim(0, height); ax.axis("off")
    ax.set_title(title, fontsize=14, fontweight="bold")
    xs = {}
    gap = width / n
    top = height - 0.6
    for i, (pid, label, kind) in enumerate(participants):
        x = gap * (i + 0.5); xs[pid] = x
        if kind == "actor":
            _actor(ax, x, top - 0.55, label, s=0.8)
            head_bottom = top - 1.05
        else:
            w = min(gap * 0.85, 2.3)
            ax.add_patch(Rectangle((x - w / 2, top - 0.75), w, 0.6, fc="#EAF2FF" if kind != "db" else "#EFFFEA", ec="black"))
            ax.text(x, top - 0.45, label, ha="center", va="center", fontsize=9.5,
                    fontweight="bold" if kind != "db" else "normal")
            head_bottom = top - 0.75
        ax.plot([x, x], [head_bottom, 0.3], ls="--", lw=0.8, color="#777")
    y = top - 1.5
    ys = []
    for (f, t, text, kind) in messages:
        ys.append(y)
        x1, x2 = xs[f], xs[t]
        if kind == "self" or f == t:
            ax.plot([x1, x1 + 0.5, x1 + 0.5, x1 + 0.05], [y, y, y - 0.3, y - 0.3], "k", lw=1)
            ax.annotate("", xy=(x1 + 0.03, y - 0.3), xytext=(x1 + 0.3, y - 0.3), arrowprops=dict(arrowstyle="->"))
            ax.text(x1 + 0.6, y - 0.1, text, fontsize=8.8, va="center")
        else:
            style = "->" if kind != "sync" else "-|>"
            ls = "--" if kind == "return" else "-"
            ax.annotate("", xy=(x2, y), xytext=(x1, y),
                        arrowprops=dict(arrowstyle=style, ls=ls, lw=1, color="black", fc="black"))
            ax.text((x1 + x2) / 2, y + 0.07, text, ha="center", va="bottom", fontsize=8.8)
        y -= step
    for (label, cond, a, b, e, econd) in frames:
        y1 = ys[a] + 0.45; y2 = ys[b] - 0.25
        ax.add_patch(Rectangle((0.15, y2), width - 0.3, y1 - y2, fill=False, lw=1, ec="#444"))
        ax.text(0.22, y1 - 0.05, f"{label}", fontsize=9, fontweight="bold", va="top",
                bbox=dict(fc="white", ec="#444", lw=0.8))
        ax.text(1.0, y1 - 0.05, f"[{cond}]", fontsize=8.5, va="top", style="italic")
        if e is not None:
            ye = ys[e] + 0.35
            ax.plot([0.15, width - 0.15], [ye, ye], ls="--", color="#444", lw=0.8)
            ax.text(0.3, ye - 0.05, f"[{econd}]", fontsize=8.5, va="top", style="italic")
    fig.tight_layout(); fig.savefig(path); plt.close(fig)
