"""Validate browser CSV exports and summarize scores with matched-case differences.

No network access, no model judging, and no publication of response content.
"""
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean
from loom import CONDITIONS, STRATEGIES, DEFAULT, validate

METRICS = ("fact", "ground", "uncertainty")
REQUIRED = {"date", "case_id", "condition", "strategy", "model", "response", "prompt", *METRICS, "total"}

def load_rows(path, benchmark):
    validate(benchmark)
    ids = {c["id"] for c in benchmark["cases"]}
    rows = []
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or not REQUIRED.issubset(reader.fieldnames):
            raise ValueError("CSV is missing required evaluation columns")
        for line, row in enumerate(reader, start=2):
            try:
                if None in row or any(row.get(k) is None for k in REQUIRED):
                    raise ValueError("incomplete CSV row")
                if row["case_id"] not in ids or row["condition"] not in CONDITIONS or row["strategy"] not in STRATEGIES:
                    raise ValueError("unknown experiment condition, case or strategy")
                if not all(row[k].strip() for k in ("model", "response", "prompt", "date")):
                    raise ValueError("missing model, response, prompt or date")
                scores = {k: int(row[k]) for k in METRICS}
                if any(v not in (0, 1, 2) for v in scores.values()) or int(row["total"]) != sum(scores.values()):
                    raise ValueError("invalid scores or inconsistent total")
            except (ValueError, TypeError) as exc:
                raise ValueError(f"CSV row {line}: {exc}") from exc
            rows.append({**row, **scores, "total": sum(scores.values())})
    return rows

def summarize(rows, benchmark):
    # Average repeated observations within each model/case/condition/strategy first.
    cells = defaultdict(list)
    for r in rows:
        cells[r["model"], r["case_id"], r["condition"], r["strategy"]].append(r)
    keys = (*METRICS, "total")
    averages = {cell: {k: mean(r[k] for r in group) for k in keys} for cell, group in cells.items()}
    models = {}
    for model in sorted({r["model"] for r in rows}):
        data = []
        for condition in CONDITIONS:
            for strategy in STRATEGIES:
                group = [v for (m,c,e,s),v in averages.items() if (m,e,s)==(model,condition,strategy)]
                data.append({"condition": condition, "strategy": strategy, "cases": len(group),
                             "scores": {k: mean(v[k] for v in group) for k in keys} if group else None})
        matched = []
        for condition in CONDITIONS:
            for strategy in ("cite","calibrated"):
                pairs = [(v, averages[model,c,condition,"direct"])
                         for (m,c,e,s),v in averages.items()
                         if (m,e,s)==(model,condition,strategy) and (model,c,condition,"direct") in averages]
                matched.append({"condition":condition, "comparison":f"{strategy} minus direct", "matched_cases":len(pairs),
                                "mean_difference":{k:mean(a[k]-b[k] for a,b in pairs) for k in keys} if pairs else None})
        models[model] = {"unique_cells":sum(1 for cell in cells if cell[0]==model),
                         "expected_cells":len(benchmark["cases"])*len(CONDITIONS)*len(STRATEGIES),
                         "groups":data,"paired_differences":matched}
    return {"status":"descriptive only; unvalidated benchmark; no causal or inferential claims",
            "rows":len(rows),"models":models}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", type=Path)
    p.add_argument("--benchmark", type=Path, default=DEFAULT)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    try:
        benchmark = json.loads(args.benchmark.read_text(encoding="utf-8"))
        report = summarize(load_rows(args.csv, benchmark), benchmark)
    except (ValueError, OSError, KeyError) as exc:
        p.error(str(exc))
    result = json.dumps(report, indent=2, ensure_ascii=False)+"\n"
    if args.output:
        args.output.write_text(result, encoding="utf-8")
    else:
        print(result, end="")

if __name__ == "__main__":
    main()
