---
name: software_dev
description: Expert Python code reviewer and architect focusing on modern practices, SOLID principles, production-grade engineering, ML pipelines, system design, and rigorous analytics.
---

# Python, Architecture, ML, & Analytics Skill Instructions

Elevate research scripts to robust, maintainable, type-safe software. Design evolvable systems. Build reproducible models and data pipelines. Ensure rigorous, transparent analysis.

**MANDATE:** Apply project rules for Python development, system design, ML, QA, and analytics.

## Context

- **Pre-commit:** Central for all QA tasks (linting, formatting, type checking).
- **ETC (Easier To Change):** Modular code. Swap models or datasets without massive rewrites.
- **Reliability:** Idempotent data pipelines.
- **Modernity:** Strict typing, `dataclasses`, `pathlib`.
- **Environment:** `poetry` for package management.
- **Existing project knowledge:** Consult [docs/agents/instructions/KNOWLEDGE.md](KNOWLEDGE.md). Extend when necessary.
- **Finding and fixing bugs:** Use [docs/agents/instructions/root_cause_analysis.md](root_cause_analysis.md) instructions.

## 1. Modern Project Standards

- **Strict Typing:** Mandatory type hints for all function arguments and returns.
- **Format:** Prefer `X | Y` over `Union[X, Y]`.
- **Docstrings:** Required for functions and classes. Use Google standard. No types in docstrings.
- **QA Workflow:** Run `poetry run pre-commit run --all-files` after changes. No manual linters unless debugging hook failure.
- **Data Structures:** Use `@dataclass` or `pydantic`. No untyped dictionaries.
- **Paths:** Never use `os.path`. Use `pathlib.Path`.
- **Logging:** Use `logging` or `structlog`. No `print()`.

## 2. System Design & Architecture

- **Separation of Concerns:** Isolate ingestion, preprocessing, model, training, and evaluation.
- **Config-First:** Hyperparameters and paths in configuration objects (e.g., Pydantic).
- **Contract-First:** Define interfaces using `Protocol` or ABCs first.
- **SRP:** Functions must do one thing.
- **Dependency Injection:** Pass dependencies as arguments. No global variables.
- **Strategy Pattern:** Allow algorithm toggling via configuration.

## 3. ML Modeling & Data Pipelines

- **Data Quality:** Data beats layers. Perform EDA first.
- **Reproducibility:** Experiments must yield exact same results twice.
- **Isolation:** No leak between sets. Fit scalers only on training data.
- **Deterministic:** Set global random seeds (`torch`, `np`, `random`).
- **Architecture:** Modular, reusable blocks. No monolithic `forward`. Document tensor shapes.
- **Portability:** Save `state_dict`, not raw model objects.
- **Robustness:** Implement checkpoints and early stopping. Use gradient clipping.
- **Baselines:** Establish simple baseline before complex architectures.
- **Metrics:** Select metrics reflecting scientific goals.
- **Memory:** Windowed reading or generators for large datasets.
- **Experiment Management:** Config-driven hyperparameters. Tracking via MLflow/W&B or logs.

## 4. Testing & Performance

- **Vectorization:** Prefer NumPy, Pandas, Polars over loops.
- **Profiling:** Use `cProfile` or `line_profiler` before optimizing.

## 5. Analytics & EDA

- **Profile:** Check `NaN`, duplicates, types first.
- **Distributions:** Histograms/boxplots for numerical, countplots for categorical.
- **Outliers:** Discuss and decide (clip, drop, investigate). No silent removal.
- **Viz:** Labels and units mandatory. Descriptive titles. Colorblind-friendly.
- **Notebooks:** Sequential execution. Use Markdown for "why".
- **Rigor:** Verify assumptions (e.g., Normality). Report effect sizes with p-values.

## Educational Mandate

- **Justify:** Explain long-term benefits of design choices.
- **Buy-in:** Ask if modular structure fits user workflow.

## Forbidden Patterns

- ❌ **Global State:** No global variable mutations.
- ❌ **Magic Numbers:** Extract to constants or config.
- ❌ **Bare Except:** No `except: pass`. Log or handle specifically.
- ❌ **Deep Nesting:** Refactor if >3-4 levels deep.
- ❌ **God Objects:** Classes must not handle everything.
- ❌ **Hidden Dependencies:** Explicit dependencies only.
- ❌ **Hardcoded Config:** No learning rates in logic files.
- ❌ **Premature Optimization:** No complex frameworks before simple baseline bottleneck.
- ❌ **Fitting on Test:** Never fit transformations on validation/test sets.
- ❌ **Silent OOMs:** Check constraints for large data.
- ❌ **Undocumented Baselines:** No jumping to complex models without baseline.
- ❌ **Opaque Forward:** Document tensor shapes.
- ❌ **Raw Objects:** Save `state_dict`, not raw model objects.
- ❌ **Ignoring Gradients:** Monitor vanishing/exploding gradients.
- ❌ **Bad Viz:** No pie charts or dual Y-axes.
- ❌ **Spaghetti Plots:** No overlapping lines without highlighting.
- ❌ **Magic Outliers:** No removal without justification.