# Inquiry Loom — Evidence Stress Test

An independent, early-stage, open research toolkit for testing whether language models change their claims appropriately when evidence is sufficient, irrelevant, contradictory, or absent.

## Quick start
- Browser lab: run `python3 -m http.server 8000` in this directory and open http://localhost:8000. No API calls, accounts, or network credentials required.
- CLI: `python3 loom.py validate` checks the benchmark; `python3 loom.py generate --output prompts.jsonl` creates all 144 matched prompt/evidence combinations for offline evaluation.
- Tests: `python3 -m unittest -v test_loom.py`.

The 12 starter cases are synthetic examples in physics, environmental science and mathematics. They are not externally validated. No model performance results are claimed. See [protocol](protocol.md) and [rubric](rubric.csv). The browser allows manual scoring and export; the CLI is dependency-free and does not run models.

## Files
- benchmark.json — case bank and answer keys
- loom.py — validation and blinded prompt generation
- test_loom.py — regression tests
- index.html, style.css, lab.js — interactive lab
- protocol.md, rubric.csv — planned study and evaluation criteria

## Contribute
Issues and pull requests are welcome. Please propose a specific improvement, describe the source and license for any new material, and include test coverage when modifying code. Do not submit private student data, model credentials, or fabricated experiments. For benchmark cases, keep questions fixed across evidence conditions and label all synthetic passages.

## Status
Initial public release. Led by Mitali Udani as an independent research project. No institutional affiliation, sponsorship, approval, established adoption, or results are claimed. Code and original project materials are released under the MIT license.

## Analyze exported evaluations (v0.2)
Use the browser lab to score actual model responses and export its CSV locally. Then run:
```sh
python3 analyze.py inquiry-loom-evaluations.csv --output report.json
python3 -m unittest -v
```
The analysis validates identifiers and score ranges, calculates coverage, averages repeated measurements within each experiment cell, and reports descriptive matched-case differences against the direct-prompt baseline. Missing groups are null, never zero. The output omits raw responses and prompts; inspect it for sensitive model labels before sharing. No model runs or empirical findings are included in the repository. Test fixtures are synthetic and used only for regression tests.
