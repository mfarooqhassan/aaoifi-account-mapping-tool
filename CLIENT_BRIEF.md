# Client brief: Amwal Commercial Bank Limited (fictional)

Private project file. Fictional client; no real bank data.

## Situation
The board of a conventional commercial bank has decided to convert to Islamic banking
over the next 18 months. The finance team holds one year-end trial balance on its old
4-digit chart of accounts and has to move to the AAOIFI 5-digit chart.
They need every old account mapped to a new one, and every account that cannot be
mapped safely listed for a decision, before anything is loaded anywhere.

## What the client receives
1. A Python tool that reads the conventional chart and trial balance (CSV) and the
   Project 1 AAOIFI chart, and writes a mapped trial balance (CSV).
2. A rule file the client can read and edit, which says how each old account maps.
3. An exceptions report: every account with no safe automatic mapping, with the reason.
4. A check that the mapped trial balance still balances and equals the old total.

## Out of scope
- Loading anything into ERPNext (file in, file out only).
- Shariah rulings, such as what happens to interest income. The tool flags it; the
  Shariah board decides.
- Migration of transactions (that is Project 10).

## Inputs
- data/input/conventional_chart.csv (account_code, account_name, account_type, normal_balance)
- data/input/trial_balance.csv (account_code, account_name, debit, credit) in PKR
- The Project 1 chart (347 accounts), copied in at Stage 2

## Standard
FAS 1 (presentation) through the Project 1 chart. Verified against the source in Stage 2.
