# Phish-Net development

## Scope and workflow

- Focus development on Standard Mode (phish). Freeze Plus Mode, ensemble optimization and advanced training. Preserve optional functionality and historical artifacts. Keep experiments inside existing notebooks and run phishtest.

- Read PROJECT_PLAN.md for course requirements, ownership and status. Inspect relevant code, tests and evidence before editing.
- Get explicit user approval before introducing application features, UI controls, execution modes, dependencies or architectural changes.
- Assignment requirements do not authorize scope expansion. If one conflicts with the agreed implementation, explain the conflict and request approval before implementing it.
- Execute only the requested phase and respect its file limits. Stop after reporting it. Never start the next phase automatically.
- Reuse DONE work. Change it only when requested or needed for a verified defect. Investigate root causes and avoid temporary workarounds.
- When scope permits, mark verified work **DONE** once in the plan and link its deliverable. Shared checkpoints require joint review.
- Prioritize clean code, correctness, simplicity, readability and maintainability. Write the minimum necessary code. Reuse existing functions and avoid duplication, wrappers and speculative abstractions.
- Keep Streamlit views thin and shared logic in small descriptive functions in src/. Prefer dependencies declared in pyproject.toml. Justify additions and update uv.lock and requirements.txt together.

## Academic workflow

- Keep experimental work in existing Jupyter notebooks whenever practical. Use them for exploration, preprocessing, experiments, training, evaluation, importance and charts. Explain each step in concise English Markdown and verify fresh-kernel execution.
- Keep only reusable or production-critical logic in Python modules. Share implementations across notebooks and the app. Avoid one-off scripts. Retire obsolete files only after preserving reproducible results, logic and test coverage.
- Prefer the minimum effective feature set. Report each fold alongside aggregate accuracy and F1. Never remove hard examples or folds to improve scores.
- Follow the approved scope in PROJECT_PLAN.md. Extract prediction inputs automatically from each original URL. Grouped validation supplements the mandatory stratified protocol. Ensembles are optional.

## Data integrity

- Treat URLs as inert text. Never visit suspicious sites during analysis. Load only trusted project models. Keep uploads and secrets out of version control.
- Preserve original datasets and historical experiments. Record provenance, seeds, sampling rules, exclusions and reasons. Never silently remove hard cases or outliers to improve scores.
- Never relabel from appearance, heuristics or predictions alone. Flag disputes for independent verification.
- Support configurable dataset paths and sample or full runs. Design for the full dataset without major rewrites.
- Use one ordered feature schema and the same extraction logic for training and inference.

## Evaluation

- Follow the phase evaluation protocol. Preserve the course baseline of stratified 70/30 with seed 42. Random stratification alone cannot establish performance on new sites. Check equivalent addresses and host/domain overlap across splits and folds.
- Reserve an independent final test set before development decisions. Never use it to guide cleanup, sampling, feature selection, tuning, calibration, thresholds or ensemble selection. Treat previously consulted sets as exploratory.
- Fit learned preprocessing, sampling and feature selection inside training folds. Use only training-side validation or out-of-fold predictions for model and decision rules. Keep calibration examples separate from their base fit.
- Tune all five course models on the same five stratified training folds. Select by tuned mean CV macro-F1. Freeze choices before evaluating each tuned model once on the final holdout.
- Save fitted pipelines, class and feature order, parameters and results. Report per-class performance, false positives, false negatives and external generalization alongside aggregate metrics. State coverage gaps.

## Verification

- Test schema validation, preprocessing, URL features, file extraction and affected prediction paths. Check split integrity and train/inference parity.
- Never fabricate data, metrics, test results or evidence. Separate confirmed defects, suspicions and methodological limitations.
- Report changes, commands actually executed, results, limitations and unresolved issues. Identify checks skipped and why.
