"""Optional pipeline runner: python main.py"""
from analysis import run_analysis, AnalysisError
try:
    r = run_analysis(); print("OK", r["cleaning"]["final_rows"], "rows;", r["timing"]["seconds"])
except AnalysisError as e:
    print("Analysis error:", e)
