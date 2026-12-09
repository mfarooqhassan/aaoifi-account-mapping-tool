# Demo script: about three minutes

1. **The problem (20 s).** "A conventional bank is converting. It has 72 accounts on its old chart. Some are ordinary, like cash and salaries. Some are interest, which cannot simply be renamed profit. This tool sorts the two kinds, safely."
2. **The rules are a table (30 s).** "Every decision is one line in a file the client can read. The program itself has no account numbers in it."
3. **The run (30 s).** "Four checks, all passing: the old trial balance balances, no account was dropped, and the mapped part plus the held-aside part add up to the old total." See `sample_reports/reconciliation.txt`.
4. **What waits for a decision (40 s).** "These accounts were not converted. For each one: its balance, why, and where it would probably go. The Shariah board decides. The finance team clears the last three." See `sample_reports/exceptions_report.md`.
5. **Try to break it (40 s).** "Remove one rule and it refuses, says why, and deletes the old results so nobody sends a stale file."
6. **The tests (20 s).** "Every refusal in the table is a tested case."
