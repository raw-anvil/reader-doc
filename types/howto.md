# Runbook

Write for someone opening an alert for the first time at 3 a.m.

1. Give one line each for when to act, the cost of inaction and the finished state. Include duration if known.
2. Check access, tools and starting state with commands and expected results.
3. Number the steps. Give one imperative, the execution location and substitutions, a command block and a success signal. Flag values to save for later.
4. Put a stop-and-check line immediately before hard-to-reverse actions. Warn locally about normal delays or mixed results.
5. Provide one end-to-end sign that the problem is resolved.
6. State the rollback window, command and verification.
7. Map exact error messages to actions in a table. Include escalation or mark the owner unassigned.
8. Record the last test date or state “Untested”.

Link to the rationale. Split necessary branches by explicit conditions. Never invent commands or output. If exact output is unknown, explain what to inspect. Keep opposite actions for one operator and target together. Split when operators differ.
