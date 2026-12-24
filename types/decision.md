# Proposal or RFC

Give the approver enough information to answer in one pass.

## First screen

1. Title the proposal with the action. “Send welcome email after signup completes.”
2. Show one current failure with real numbers in one or two sentences.
3. Put each decision in `.ask` with a recommendation and one reason. Include decision maker and deadline or mark them pending.
4. Show before and after for a change or a common-scale comparison for a choice.

## Supporting sections

5. Follow the same numbers through the proposed flow, including failure.
6. Compare every credible option, including doing nothing, in one table with a criterion per row. Give the preferred option’s downside equal prominence. Separate estimates from measurements.
7. When scope could be misunderstood, state up to three goals and three exclusions.
8. Specify rollout order, rollback triggers, rollback procedure and success signals. Mark missing decisions explicitly.
9. Identify new manual work for other teams or operators.
10. Show changes in execution order, pairing current and future behavior. Add a code reading map if possible.
11. Connect each unknown to the decision it could change.

Omit empty sections except rollout and rollback. Keep implementation instructions, entire schemas and straw alternatives out. Record an approved choice in an [ADR](adr.md).
