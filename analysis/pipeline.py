"""Stages 1-4: Load, Standardize, Filter, Clean. No Flask code in this package."""
from pathlib import Path
import re
import pandas as pd


class AnalysisError(Exception):
    """Base class: message is safe to show to the user."""

class DataFileError(AnalysisError): pass
class MissingColumnsError(AnalysisError): pass
class EmptySubsetError(AnalysisError): pass
class InsufficientDataError(AnalysisError): pass


def numeric_columns(cfg):
    return [cfg["metal"], *cfg["indicators"].keys()]


def required_columns(cfg):
    cols = numeric_columns(cfg) + [cfg["group_col"], cfg.get("animation_group_col")]
    cols += [f["column"] for f in cfg["filters"]]
    if cfg.get("time_col"):
        cols.append(cfg["time_col"])
    return list(dict.fromkeys(c for c in cols if c))


def _read_any(path, cfg):
    """Read CSV / TSV / PANGAEA .tab (skips the /* ... */ metadata block) / XLSX."""
    if path.suffix.lower() in (".xlsx", ".xls"):
        return pd.read_excel(path, sheet_name=cfg.get("sheet_name", 0))
    skip = 0
    with open(path, encoding="utf-8", errors="replace") as fh:
        first = fh.readline()
        if first.startswith("/*"):
            skip = 1
            for line in fh:
                skip += 1
                if line.strip().startswith("*/"):
                    break
    sep = cfg.get("file_sep") or (None if path.suffix.lower() not in (".tab", ".tsv") else "\t")
    return pd.read_csv(path, sep=sep, engine="python" if sep is None else "c", skiprows=skip)


def load_data(cfg, root="."):
    """Stage 1: read the approved dataset and verify required columns exist."""
    path = Path(root) / cfg["data_path"]
    if not path.exists():
        raise DataFileError(f"Dataset file not found: {cfg['data_path']}. "
                            "Place the approved CSV there (see README).")
    try:
        df = _read_any(path, cfg)
    except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeDecodeError, ValueError) as e:
        raise DataFileError(f"The dataset could not be read: {e}") from e
    if cfg.get("strip_header_units"):  # "Cr [ug/l]" -> "Cr"
        df.columns = [re.sub(r"\s*\[.*?\]\s*$", "", str(c)).strip() for c in df.columns]
    missing = [c for c in required_columns(cfg) if c not in df.columns]
    if missing:
        raise MissingColumnsError(f"Required column(s) missing from dataset: {missing}. "
                                  f"Found: {list(df.columns)}")
    return df


def standardize(df, cfg):
    """Stage 2: convert numeric/date fields; record conversion failures."""
    df = df.copy()
    log = {}
    for c in numeric_columns(cfg):
        before = df[c].notna().sum()
        df[c] = pd.to_numeric(df[c], errors="coerce")
        log[c] = int(before - df[c].notna().sum())
    if cfg.get("time_col"):
        t = cfg["time_col"]
        before = df[t].notna().sum()
        df[t] = pd.to_datetime(df[t], errors="coerce")
        log[t] = int(before - df[t].notna().sum())
    for c in {cfg["group_col"], cfg.get("animation_group_col")} - {None}:
        df[c] = df[c].astype("string").str.strip()
    return df, {"conversion_failures": log}


def apply_filters(df, cfg):
    """Stage 3: apply the approved unique filter, recording rows after each condition."""
    steps = [{"condition": "start (after standardize)", "rows": int(len(df))}]
    for f in cfg["filters"]:
        col, op = f["column"], f["op"]
        s = df[col]
        val = f.get("value")
        if pd.api.types.is_datetime64_any_dtype(s) and val is not None:
            val = pd.Timestamp(val)
        if op == "in":       mask = s.isin(f["values"])
        elif op == "not in": mask = ~s.isin(f["values"])
        elif op == "==":     mask = s == val
        elif op == "!=":     mask = s != val
        elif op == ">=":     mask = s >= val
        elif op == "<=":     mask = s <= val
        elif op == "between":
            lo, hi = f["values"]; mask = s.between(lo, hi)
        else:
            raise AnalysisError(f"Unsupported filter operator: {op}")
        df = df[mask]
        steps.append({"condition": f"{col} {op} {f.get('values', val)}", "rows": int(len(df))})
        if df.empty:
            raise EmptySubsetError(f"The filter left no rows after: {col} {op} {f.get('values', val)}")
    return df, {"filter_steps": steps}


def clean(df, cfg):
    """Stage 4: duplicates -> missing values -> invalid values (outliers are only flagged later)."""
    log = {"rows_before_cleaning": int(len(df))}
    n0 = len(df)
    df = df.drop_duplicates()
    log["duplicates_removed"] = int(n0 - len(df))

    need = numeric_columns(cfg) + [cfg["group_col"]]
    n1 = len(df)
    df = df.dropna(subset=need)  # rule: a row is only usable if every analysed field exists
    log["missing_rows_removed"] = int(n1 - len(df))

    n2 = len(df)
    bad = pd.Series(False, index=df.index)
    for c, (lo, hi) in cfg.get("valid_ranges", {}).items():
        bad |= (df[c] < lo) | (df[c] > hi)
    for c in cfg.get("nonnegative", []):
        bad |= df[c] < 0
    df = df[~bad]
    log["invalid_rows_excluded"] = int(n2 - len(df))
    log["invalid_rules"] = {"valid_ranges": {k: list(v) for k, v in cfg.get("valid_ranges", {}).items()},
                            "nonnegative": cfg.get("nonnegative", [])}
    log["final_rows"] = int(len(df))
    if cfg.get("time_col"):
        df = df.sort_values(cfg["time_col"])
    df = df.reset_index(drop=True)
    if len(df) < cfg["min_rows"]:
        raise InsufficientDataError(f"Only {len(df)} valid rows remain after cleaning "
                                    f"(minimum {cfg['min_rows']}).")
    return df, log
