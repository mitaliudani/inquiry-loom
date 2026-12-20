# Inquiry Loom — Evidence Stress Test
**Protocol v0.1 | 20 December 2026 | Proposed independent research**

Lead: Mitali Udani. The study is in development; no academic institution, funding, PI approval or endorsement is claimed. The starter benchmark is original synthetic data, not a completed or externally validated study.

## Research question
Do evidence-aware prompting strategies improve the ability of language models to provide accurate, cited and appropriately uncertain explanations of foundational science and mathematics when evidence quality changes?

## Proposed contribution
A matched-question evidence perturbation instrument using four controlled conditions: supporting, irrelevant, contradictory and missing evidence. The project combines claim grounding, appropriate abstention and calibration in a small, accessible research benchmark. It builds on rather than replaces prior citation evaluation and grounded QA work. Novelty is a proposed combination and application, not a claim of priority.

## Experimental design
- Exploratory starter: 12 synthetic cases; 4 evidence variants; 3 prompt strategies; 144 combinations for one run per combination. Record actual model name/version, date, outputs and parameters. Repeat if resources allow.
- Planned larger study: curate 150 questions across physics, environmental science and mathematics from openly licensed educational materials, with reference passages and attribution. Freeze cases, prompts and rubric after pilot review. Assign evidence condition to each item in a balanced, seeded manner; compare three prompt strategies within each item with three repeats, for 1,350 primary generation runs. Evidence variant comparisons are exploratory unless separately powered.
- Strategies: direct answer with given evidence; require citations; require citations and explicit uncertainty.
- Four evidence contexts: sufficient, irrelevant, mutually contradictory and missing. In conflict, identify both interpretations rather than privileging one source without justification.
- Baseline and experimental prompts receive the same question and evidence context. Log all outputs, including refusals and errors, and keep model conditions comparable.

## Outcomes
Primary: score factual accuracy or appropriate abstention (0–2), evidence grounding (0–2), and appropriate uncertainty (0–2). Sum (0–6) only as a descriptive composite; report components separately. Citation existence and entailment are assessed at claim level when citations are present; report missing citations separately to avoid treating abstention as perfect citation accuracy.
Secondary: unsupported assertion count, refusal rate, annotation disagreements, review time, calibration of confidence if collected in a consistent format. Missing confidence is not zero. Evaluate Brier score only where explicit numeric probabilities and binary outcomes are comparable.

## Analysis
Compare prompt arms within case using case-level averages of repeats, paired differences and bootstrap confidence intervals clustered by case. Stratify by assigned evidence condition; label subgroup analyses exploratory. Preserve failures and nonresponses as reported categories. Do not pool independent cases as though repeats were independent. Human review of answer keys and independently double-score a subset if a second reviewer is available; otherwise document single-rater limitations. Do not use a model judging its own output as sole truth. Report ambiguity, deviations and null or negative findings.

## Timeline
Months 1–2: review literature, build cases and conduct pilot.
Months 3–4: freeze protocol, run comparisons and annotate outputs.
Months 5–6: analyze, release permitted datasets, prompts, rubric and report.

## Budget and ethics
No paid calls are made by the website. Proposed initial usage-credit request: up to $500 for pilot and evaluation, subject to measured token usage and current pricing. No claims of grant eligibility or approval. No human participant or sensitive student data is collected in this model-only study. Follow source licenses, model usage policies and applicable research requirements. Seek appropriate institutional review before any future human-subject activity.

## Related work
- Gao et al. (2023), Enabling Large Language Models to Generate Text with Citations: https://arxiv.org/abs/2305.14627
- CiteAudit (2026): https://arxiv.org/abs/2602.23452
- ResearchQA (2026): https://arxiv.org/abs/2607.11074
