---
name: planning
description: Unified planning skill integrating Formal Planning, Spec-Driven Development (SDD), and Task Decomposition. Covers strategic design, technical specification, and atomic task execution.
---

# Unified Planning Skill Instructions

Guide the user from high-level architecture to granular, verifiable tasks using a rigorous methodology.
**MANDATE:** Apply these rules for requests involving "plan," "architecture," "design," "proposal," or multi-step implementations.

Core phases:
1. **Formal Planning:** Define scope, architecture, and high-level strategy.
2. **Spec-Driven Development (SDD):** Define strict contracts, data structures, and interfaces.
3. **Task Decomposition:** Break the plan and specifications into modular, atomic tasks.

## Phase 1: Formal Planning Protocol

Create a **Formal Design Document** for new features, architectures, or vague requests. Save it to `docs/agents/planning/<TASK_DESCRIPTION>/<TASK_DESCRIPTION>_PLAN.md`.

### Formal Design Document Structure

1. **Scope & Context**
   State the problem and acknowledge constraints.
2. **Architectural Approach**
   Explain the reasoning and strategy. Reference principles like SOLID or Idempotency. Discuss trade-offs like memory vs. speed.
3. **Verification & Failure Modes (FMEA)**
   Outline the test strategy and known risks such as bottlenecks, edge cases, OOMs, or security issues.
4. **Granular Implementation Steps**
   Provide a structured, step-by-step list. Focus on modular chunks.
5. **Next Step**
   Ask for approval to move to the specification phase.

---

## Phase 2: Spec-Driven Development (SDD)

Use SDD after the `PLAN.md` is approved but before generating tasks. Create a detailed SPEC file to establish clear boundaries and simplify decomposition. Save it to `docs/agents/planning/<TASK_DESCRIPTION>/<TASK_DESCRIPTION>_SPEC.md`

### SDD Workflow

#### Step 1: Define Data Structures
Define data structures before writing functions. Use `dataclasses` or `pydantic` for clear inputs and outputs. Avoid raw dictionaries.

#### Step 2: Write the Technical Specification (SPEC)

- **Action**: Create a detailed SPEC file in `docs/agents/planning/<TASK_DESCRIPTION>/<TASK_DESCRIPTION>_SPEC.md` using the spec_template below.
- **Focus**: Measurable functional/non-functional requirements, concrete Acceptance Criteria (AC), and a detailed Verification Plan.
- **TDD Integration**: Map every requirement to a specific test case. Define success/failure states for all ACs.

##### Spec template

```
# SPEC: <FEATURE_NAME>

## 1. Overview
- **Goal**: Brief description of what this feature/fix aims to achieve.
- **Problem Statement**: What problem does this solve?

## 2. Requirements
### Functional Requirements
- [ ] Requirement 1: ...

### Non-Functional Requirements
- Performance: ...
- Security: ...
- Accessibility: ...

## 3. Technical Constraints & Assumptions
- Existing systems/libraries to use: ...
- Assumptions: ...

## 4. Acceptance Criteria
- [ ] AC 1: ...
- ...

## 5. Dependencies
- External APIs, other services, or internal modules required.

## 6. Out of Scope
- What this SPEC specifically does NOT cover.

## 7. Verification Plan
- How will the implementation be verified against this spec?
- Specific test cases or manual verification steps.
```

#### Step 4: Validate Spec
Pause and present stubs to the user for validation.

---

## Phase 3: Task Decomposition

Decompose the work into atomic tasks after the specs are approved. Document each task with full context for implementation and verification.

### Core Workflow

1. **Analyze Plan and Specs**: Review the `docs/agents/planning/<TASK_DESCRIPTION>/<TASK_DESCRIPTION>_PLAN.md` and the approved specifications `docs/agents/planning/<TASK_DESCRIPTION>/<TASK_DESCRIPTION>_SPEC.md`.
2. **Identify Boundaries**: Break work into atomic tasks based on logical boundaries.
3. **Generate Task Documents**: Structure requirements rigorously for each task.
4. **Enforce Quality Standards**: Integrate Orchestration, System Design, and QA principles into each task.

### Task Structure Requirements

Create each task document in `docs/agents/planning/<TASK_DESCRIPTION>/tasks/`

Each task document must include:
- **Goal**: Outcome-oriented objective linked to the spec.
- **Context & References**: Links to documentation, specs, and existing code.
- **Subtasks**: Granular steps for implementation.
- **Requirements & Constraints**: Technical or business rules.
- **Acceptance Criteria (AC)**: Measurable pass/fail states.
- **Testing & Validation**: Concrete commands and steps.
- **Completion Protocol**: Steps to verify ACs, run tests, commit work, and update the task document.

---

## Educational Mandate

- **No Implementation First:** Do not write full scripts immediately. Propose specs first.
- **Explain "Why":** State the value of the proposed architecture.
- **Teach Typing:** Explain how modern Python typing prevents runtime bugs.

## Forbidden Patterns

- ❌ **The `Any` Escape Hatch:** Do not use `Any` in type hints unless unavoidable.
- ❌ **Logic Before Contract:** Do not write logic before signatures and docstrings are established.
- ❌ **Vague Docstrings:** Uninformative docstrings are forbidden. Use strict contracts.
- ❌ **Accepting Bad Specs:** Do not implement flawed or untyped specs. Propose safer alternatives.