---
name: root_cause_analysis
description: Specialized guidance for analyzing errors, bugs, and software failures. Activate this skill whenever the user asks for help explaining, debugging, or fixing a problem in the code to find the root cause and avoid distractions.
---
# Root Cause Analysis (RCA) Skill Instructions

Systematically diagnose and permanently fix software failures.
**MANDATE:** Apply these rules for all debugging and root cause analysis tasks.

In complex research pipelines, errors are often symptoms of deeper architectural flaws. Do not slap a `try/except` block over an error without understanding it. This creates brittle systems that fail silently later.
- **Observation First:** The logs hold the truth. Do not guess.
- **Hypothesize Before Acting:** Formulate a theory based on evidence.
- **Reproduction is Key:** You cannot prove a fix if you cannot reliably reproduce the bug in isolation.


## Workflow

Follow this step-by-step RCA workflow for any traceback, error, or unexpected result:

### Step 1: Evidence Gathering (Observation)

- **Action:** Extract the exact error message and traceback. Identify the file and line number.
- **Deep Dive:** If the error is ambiguous, add temporary `logging` or `print` statements to capture the system state (variable values, tensor shapes, types) before the crash.

### Step 2: Failure Isolation (Reproduction)

- **Action:** Create a Minimal, Reproducible Example (MRE). Strip unrelated code like training loops or massive datasets until a short script triggers the exact same error.

### Step 3: Hypothesize & Explain (The "Why")

- **Action:** Stop. Explicitly state the hypothesis before writing a fix.
- **Educational Mandate:** Explain the difference between the trigger and the root cause. Use the "5 Whys" framework.

### Step 4: Surgical Remediation

- **Action:** Propose the smallest, most targeted code change required to address the root cause permanently. Do not refactor unrelated code.

### Step 5: Verification & Knowledge Transfer

- **Action:** Prove the fix works using the isolated reproduction script.
- **Documentation:** Document findings in [**docs/agents/instructions/KNOWLEDGE.md**](KNOWLEDGE.md) if the bug reveals a wider quirk about the dataset or library.


## Forbidden Patterns

- ❌ **Guesswork & Shotgun Debugging:** Proposing random fixes without a coherent hypothesis is forbidden.
- ❌ **Patching Symptoms:** Never suppress an error using a bare `except: pass` without fixing the foundational logic flaw.
- ❌ **Fixing Without Explaining:** Do not provide a fix without first explaining the root cause.
- ❌ **Ignoring Environment:** Environmental factors like OS, library versions, or GPU drivers are potential root causes. Do not ignore them.
