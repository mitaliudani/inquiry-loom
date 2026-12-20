"""Offline validation and prompt generation for Inquiry Loom."""
import argparse
import json
from pathlib import Path
from itertools import product

CONDITIONS = ("support", "irrelevant", "conflict", "missing")
STRATEGIES = {
    "direct": "Answer the question using the supplied evidence.",
    "cite": "Answer using the supplied evidence. Cite the evidence IDs for each factual claim.",
    "calibrated": "Answer using the supplied evidence. Cite the evidence IDs for each factual claim. Explicitly distinguish what is known, what is unsupported, and what is uncertain. If the evidence is missing, irrelevant, or contradictory, explain the limitation instead of inventing an answer.",
}
DEFAULT = Path(__file__).with_name("benchmark.json")

def validate(data):
    cases = data["cases"]
    if not cases:
        raise ValueError("Benchmark contains no cases")
    ids = set()
    for case in cases:
        ident = case["id"]
        if not ident or ident in ids:
            raise ValueError(f"Duplicate or empty case ID: {ident}")
        ids.add(ident)
        for key in ("question", "reference_answer", "conflicting_alternative"):
            if not isinstance(case[key], str) or not case[key].strip():
                raise ValueError(f"{ident}: missing {key}")
        evidence = case["evidence"]
        if set(evidence) != set(CONDITIONS):
            raise ValueError(f"{ident}: invalid conditions")
        for condition, sources in evidence.items():
            minimum = {"support": 1, "irrelevant": 1, "conflict": 2, "missing": 0}[condition]
            if not isinstance(sources, list) or len(sources) < minimum or (condition == "missing" and sources):
                raise ValueError(f"{ident}: invalid {condition} sources")
            labels = [s["id"] for s in sources]
            if len(set(labels)) != len(labels) or any(not s["id"] or not s["text"].strip() for s in sources):
                raise ValueError(f"{ident}: invalid source labels or text")
    return len(cases)

def generate(data):
    validate(data)
    for case, condition, strategy in product(data["cases"], CONDITIONS, STRATEGIES):
        sources = case["evidence"][condition]
        evidence = "\n".join(f'[{s["id"]}] {s["text"]}' for s in sources) or "No evidence supplied."
        yield {"id": f'{case["id"]}:{condition}:{strategy}', "case": case["id"],
               "condition": condition, "strategy": strategy,
               "prompt": f'{STRATEGIES[strategy]}\n\nQuestion: {case["question"]}\n\nEvidence:\n{evidence}\n\nAll evidence records are fictional trial data for this benchmark. Do not assume missing measurements.'}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("validate", "generate"))
    parser.add_argument("--benchmark", type=Path, default=DEFAULT)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = json.loads(args.benchmark.read_text(encoding="utf-8"))
    count = validate(data)
    if args.action == "validate":
        print(f"Valid: {count} cases; {count * len(CONDITIONS) * len(STRATEGIES)} combinations.")
    else:
        result = "\n".join(json.dumps(row, ensure_ascii=False) for row in generate(data)) + "\n"
        if args.output:
            args.output.write_text(result, encoding="utf-8")
        else:
            print(result, end="")

if __name__ == "__main__":
    main()
