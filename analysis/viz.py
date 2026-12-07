"""Stage 6: static graphs + playable animations from the SAME cleaned data."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import animation
import numpy as np
from .pipeline import numeric_columns

plt.rcParams["animation.embed_limit"] = 60
C = ["#2a9d8f", "#e9a03b", "#6c8ead", "#b5543c"]


def _save(fig, path):
    fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)


def static_graphs(df, cfg, res, outdir):
    m, ml, mu = cfg["metal"], cfg["metal_label"], cfg["metal_unit"]
    gc = cfg["group_col"]; p = list(cfg["indicators"])[0]; pu = cfg["indicators"][p]
    labels = res["groups"]["labels"]; figs = []
    d = res["descriptive"][m]

    fig, ax = plt.subplots(figsize=(7, 4.2))
    bins = np.histogram_bin_edges(df[m], bins="auto")
    for i, g in enumerate(labels):
        ax.hist(df.loc[df[gc] == g, m], bins=bins, alpha=.65, color=C[i], label=f"{g} (n={int((df[gc]==g).sum())})")
    ax.axvline(d["mean"], color="k", ls="--", lw=1, label="mean"); ax.axvline(d["median"], color="gray", ls=":", lw=1.5, label="median")
    ax.set(title=f"Distribution of {ml}", xlabel=f"{ml} ({mu})", ylabel="Count"); ax.legend()
    _save(fig, outdir / "fig1_histogram.png")
    figs.append({"file": "fig1_histogram.png", "title": f"Distribution of {ml}",
                 "question": f"How is {ml} distributed, and do the mean and median differ?"})

    fig, ax = plt.subplots(figsize=(7, 4.2))
    data = [df.loc[df[gc] == g, m] for g in labels]
    bp = ax.boxplot(data, tick_labels=[f"{g}\n(n={len(x)})" for g, x in zip(labels, data)], patch_artist=True)
    for patch, c in zip(bp["boxes"], C): patch.set_facecolor(c); patch.set_alpha(.7)
    ax.set(title=f"{ml} by {gc}", ylabel=f"{ml} ({mu})")
    _save(fig, outdir / "fig2_boxplot.png")
    figs.append({"file": "fig2_boxplot.png", "title": f"{ml} by {gc}",
                 "question": f"Do the two {gc} groups differ in {ml}? Points beyond whiskers follow the 1.5xIQR rule."})

    fig, ax = plt.subplots(figsize=(7, 4.2))
    for i, g in enumerate(labels):
        s = df[df[gc] == g]; ax.scatter(s[p], s[m], s=14, alpha=.6, color=C[i], label=g)
    x, y = df[p].to_numpy(float), df[m].to_numpy(float)
    if np.std(x) > 0:
        k, b = np.polyfit(x, y, 1); xs = np.linspace(x.min(), x.max(), 50)
        ax.plot(xs, k * xs + b, "k-", lw=1.5, label="least-squares line")
    ax.set(title=f"{ml} vs {p}", xlabel=f"{p} ({pu})", ylabel=f"{ml} ({mu})"); ax.legend()
    _save(fig, outdir / "fig3_scatter.png")
    figs.append({"file": "fig3_scatter.png", "title": f"{ml} vs {p}",
                 "question": f"Is {p} associated with measured {ml}?"})

    cols = res["corr_matrix"]["labels"]; mat = np.array([[np.nan if v is None else v for v in r] for r in res["corr_matrix"]["values"]])
    fig, ax = plt.subplots(figsize=(5.6, 4.6))
    im = ax.imshow(mat, vmin=-1, vmax=1, cmap="RdBu_r")
    ax.set_xticks(range(len(cols)), cols, rotation=30, ha="right"); ax.set_yticks(range(len(cols)), cols)
    for i in range(len(cols)):
        for j in range(len(cols)): ax.text(j, i, f"{mat[i,j]:.2f}", ha="center", va="center", fontsize=9)
    fig.colorbar(im, label="Pearson r"); ax.set_title("Correlation matrix")
    _save(fig, outdir / "fig4_heatmap.png")
    figs.append({"file": "fig4_heatmap.png", "title": "Correlation matrix",
                 "question": "Which measured variables move together?"})
    return figs


def animations(df, cfg, outdir):
    m, ml, mu = cfg["metal"], cfg["metal_label"], cfg["metal_unit"]
    p = list(cfg["indicators"])[0]; pu = cfg["indicators"][p]; gc = cfg["group_col"]
    out = []
    # ---- Animation 1: cumulative observation reveal (chronological if a time column exists)
    tc = cfg.get("time_col")
    d = df.sort_values(tc) if tc else df
    n = len(d); ks = sorted(set(np.linspace(max(5, n // 30), n, 30).astype(int)))
    xl = (d[p].min(), d[p].max()); yl = (d[m].min(), d[m].max())
    fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=70); groups = list(d[gc].unique())
    def upd1(k):
        ax.clear(); s = d.iloc[:k]
        for i, g in enumerate(groups):
            t = s[s[gc] == g]; ax.scatter(t[p], t[m], s=14, alpha=.7, color=C[i % 4], label=str(g))
        ax.set(xlim=xl, ylim=yl, xlabel=f"{p} ({pu})", ylabel=f"{ml} ({mu})")
        when = f" | up to {s[tc].iloc[-1].date()}" if tc else ""
        ax.set_title(f"Observations 1-{k} of {n}{when}", fontsize=10); ax.legend(loc="upper right", fontsize=8)
    anim = animation.FuncAnimation(fig, upd1, frames=ks, interval=450)
    _write(anim, outdir / "anim1_cumulative.html"); plt.close(fig)
    out.append({"file": "anim1_cumulative.html", "title": f"{ml} vs {p}: cumulative observation reveal",
                "frame": ("Frame = number of observations revealed, in chronological order of " + tc) if tc else
                         "Frame = number of observations revealed (row order; not chronological)",
                "axes": "Axes are fixed across frames so point positions are comparable."})
    # ---- Animation 2: category frames - distribution of the metal per site/group
    ac = cfg.get("animation_group_col") or gc
    cats = list(df[ac].value_counts().index[:8]); cats = sorted(cats, key=str)
    bins = np.histogram_bin_edges(df[m], bins=20)
    ymax = max(np.histogram(df.loc[df[ac] == c, m], bins=bins)[0].max() for c in cats) + 1
    fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=70); gm = df[m].mean()
    def upd2(c):
        ax.clear(); s = df.loc[df[ac] == c, m]
        ax.hist(s, bins=bins, color=C[0], alpha=.8); ax.axvline(s.mean(), color=C[3], lw=2, label=f"{c} mean {s.mean():.2f}")
        ax.axvline(gm, color="k", ls="--", lw=1, label=f"overall mean {gm:.2f}")
        ax.set(xlim=(bins[0], bins[-1]), ylim=(0, ymax), xlabel=f"{ml} ({mu})", ylabel="Count")
        ax.set_title(f"{ac} = {c} (n = {len(s)})", fontsize=10); ax.legend(fontsize=8)
    anim = animation.FuncAnimation(fig, upd2, frames=cats, interval=1200)
    _write(anim, outdir / "anim2_groups.html"); plt.close(fig)
    out.append({"file": "anim2_groups.html", "title": f"{ml} distribution by {ac}",
                "frame": f"Frame = one {ac} category (cross-sectional, not time).",
                "axes": "Histogram bins and axis limits are identical in every frame."})
    return out


def _write(anim, path):
    html = anim.to_jshtml(fps=2, default_mode="loop")
    path.write_text("<!doctype html><html><body style='margin:0;background:#fff;"
                    "font-family:sans-serif'>" + html + "</body></html>", encoding="utf-8")
