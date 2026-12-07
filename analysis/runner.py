"""Stage 7-8 orchestration: runs the pipeline and exports all outputs."""
import json, time
from pathlib import Path
from . import pipeline as P, stats as S, viz as V
from .config import CONFIG


def run_analysis(cfg=CONFIG, root="."):
    root = Path(root); t = {}; T0 = time.perf_counter()
    out_s, out_a, out_t = (root / "outputs" / d for d in ("static", "animations", "tables"))
    for d in (out_s, out_a, out_t, root / "data" / "cleaned"): d.mkdir(parents=True, exist_ok=True)

    def tick(name, t0): t[name] = round(time.perf_counter() - t0, 3)
    s = time.perf_counter(); raw = P.load_data(cfg, root); tick("load", s)
    s = time.perf_counter(); df, l2 = P.standardize(raw, cfg); tick("standardize", s)
    s = time.perf_counter(); df, l3 = P.apply_filters(df, cfg); tick("filter", s)
    s = time.perf_counter(); df, l4 = P.clean(df, cfg); tick("clean", s)
    s = time.perf_counter(); res = S.analyze(df, cfg); tick("analyze", s)
    res["interpretations"] = S.interpret(res, cfg)
    flags = res.pop("_flags")
    s = time.perf_counter(); figs = V.static_graphs(df, cfg, res, out_s); anims = V.animations(df, cfg, out_a); tick("visualize", s)

    df.to_csv(root / "data" / "cleaned" / "cleaned_data.csv", index=False)
    summary = {"raw_rows": int(len(raw)), **l2, **l3, **l4}
    res.update({"cleaning": summary, "figures": figs, "animations": anims,
                "meta": {"topic_id": cfg["topic_id"], "title": cfg["title"], "source": cfg["dataset_source"],
                         "license": cfg["dataset_license"], "subset": cfg["filter_description"],
                         "is_demo": cfg["is_demo_data"], "units": cfg["indicators"] | {cfg["metal"]: cfg["metal_unit"]}}})
    t["total"] = round(time.perf_counter() - T0, 3)
    res["timing"] = {"seconds": t, "rows_raw": int(len(raw)), "rows_final": int(len(df)),
                     "scope": "load through export, single run on the local machine"}
    (out_t / "results.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    (out_t / "cleaning_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    import pandas as pd
    pd.DataFrame(res["descriptive"]).T.to_csv(out_t / "descriptive_stats.csv")
    return res
