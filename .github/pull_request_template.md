# Pull Request

## 🔗 Related Issues

<!-- Link to the issue(s) this PR addresses. Use keywords like "Closes #123" or "Fixes #123". -->

-

## 📝 What changes in this PR and why?

<!-- Explain the changes from a high level. Focus on the "why" to demonstrate understanding. -->

- **Problem**:
- **Solution**:
- **Design Choices**:
  - Why was this specific implementation chosen?
  - Does it follow the project's preferred patterns (Composition, DI, Polymorphism)?

## 🤖 Agent Interaction Context (Optional)

<!-- If you used an AI agent for this PR, please fill this section. Otherwise, you can delete it. -->

- **Plan Reference**: [Link to PLAN.md or Task Manifesto, in docs/agents/specific_pr_folder]
- **Goal**: What were you trying to achieve with the agent?
- **Prompts/Strategy**: Briefly describe the prompts or strategy used.
- **Agent Contribution**: Which parts were generated vs. manually refined?

## 🧪 Verification & Testing

<!-- Describe the testing strategy. How did you verify correctness against hallucinations? -->

- [ ] **Unit/integration Tests**: Added/updated in `tests/`.
- [ ] **Linting & Types**: Run `poetry run pre-commit run --all-files`.
- [ ] **Manual Verification**: Steps taken to confirm behavior.
- [ ] **Edge Cases**: Handled (e.g., null inputs, empty dataframes, CRS mismatches).

## ⚠️ Failure Modes & Risks

<!-- What could go wrong? Reflect on potential limitations. -->

- **Potential Bugs**:
- **Assumptions**: What assumptions were made (e.g., about data schema or hardware)?
- **Security/Performance**: Any concerns (e.g., OOM on large datasets, secret leakage)?

## 🧠 Deep Dive & Learning

<!-- What did you learn? -->

- **Key Takeaways**:
- **Challenges/Agent Limitations**: Where did the process struggle?
- **Code Understanding**: Verify you understand the code submitted. (Yes/No)

## ✅ Checklist

- [ ] I have read and understood the code.
- [ ] I have verified that the logic fits the project architecture (SOLID principles).
- [ ] **Docstrings** follow Google format.
- [ ] **Type Hinting** is applied to all new functions/classes.
- [ ] All tests and linters pass locally.
