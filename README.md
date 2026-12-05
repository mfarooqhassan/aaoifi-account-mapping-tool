# Conventional-to-AAOIFI account mapping tool

A Python tool that moves a conventional bank's chart of accounts and trial balance onto an
AAOIFI chart of accounts, and lists every account it cannot map safely for a Shariah board
to decide. File in, file out. Nothing is loaded into any system.

Demonstration client: Amwal Commercial Bank Limited (fictional, no real data).

## The business problem

A conventional bank that converts to Islamic banking holds years of accounts on its old chart,
such as "Mark-up on loans" and "Savings deposits". Someone must decide where each old account
goes in the new chart. A wrong mapping puts a number in the wrong place in the Islamic
statements, and some accounts, such as interest income, cannot be mapped by a clerk at all.

This tool maps what is safe to map and refuses the rest, with a reason and a likely home.

## What it does

```mermaid
flowchart LR
  A[Client chart] --> E[mapper.py]
  B[Client trial balance] --> E
  C[AAOIFI chart] --> E
  D[Rule file] --> E
  E --> F[Mapped trial balance]
  E --> G[Held-aside accounts]
  E --> I[Reconciliation]
  G --> H[Exceptions report]
```

| Input | File |
|---|---|
| The client's old chart | `data/input/conventional_chart.csv` |
| The client's year-end trial balance | `data/input/trial_balance.csv` |
| The AAOIFI chart (304 postable accounts) | `data/input/aaoifi_chart_p01.csv` |
| The mapping rules, one row per old account | `rules/mapping_rules.csv` |

| Output | What it is |
|---|---|
| `data/output/mapped_trial_balance.csv` | The trial balance on the AAOIFI chart, each line showing the old accounts it came from |
| `data/output/held_aside.csv` | Accounts that wait for a decision, with reason and likely home |
| `data/output/reconciliation.txt` | Proof that nothing was lost |
| `data/output/exceptions_report.html` and `.md` | The document a Shariah board reads |

## Result on the demonstration client

| | |
|---|---|
| Old accounts with a balance | 72 |
| Mapped automatically | 42 old accounts into 42 new accounts |
| Held aside | 30 (27 for the Shariah board, 3 for the finance team) |
| Old trial balance total | PKR 105,493,312,976.00 on each side |
| Net balance held aside | Dr PKR 20,462,411,821.00 |

Examples of accounts that map automatically:

| Old account | Balance (PKR) | New account |
|---|---|---|
| 1001 Cash in hand | Dr 450,670,536.00 | 11100 Cash in Hand |
| 1402 Fixed assets - furniture and fittings | Dr 380,744,599.00 | 16130 Furniture and Fixtures |
| 1409 Accumulated depreciation | Cr 820,761,891.00 | 16150 Accumulated Depreciation on Premises |
| 3003 Unappropriated profit | Cr 2,614,820,120.00 | 42200 Retained Earnings |
| 5010 Salaries and allowances | Dr 1,450,122,931.00 | 62110 Salaries and Wages |
| 1290 Provision against loans | Cr 1,700,619,299.00 | 12900 Allowance for Financing Losses |

Interest-based accounts do not map. Examples held aside: mark-up on loans, mark-up on deposits,
treasury bills, savings deposits and the loan book. Each appears in the exceptions report with
the reason it was not mapped and the account it would most likely go to once the board decides.

## How to run it

```
python3 -m unittest discover -s tests -v
```

```
python3 src/mapper.py
```

```
python3 src/exceptions_report.py
```

## The rule file is the only place a mapping lives

The engine contains no account numbers. A test reads its source and fails if one appears.
To change a decision, edit `rules/mapping_rules.csv`; see `rules/README.md` for the columns.

## Safety checks

The tool checks these before it writes anything, and refuses with a plain message otherwise:

| Check | Refused when |
|---|---|
| Amounts | text, `NaN` or a negative number appears in an amount |
| Columns | a required column is missing |
| Trial balance | it is empty, does not balance, or lists an account twice |
| Charts | either chart lists an account number twice |
| Same chart | a trial balance name differs from the client's chart name for the same code |
| Rules | an account has no rule, a rule is stale, or a rule points to a group heading or an unknown account |
| Reconciliation | mapped plus held-aside balances do not equal the old total, to the cent |

A refused run deletes the output files of any earlier run, so an old result cannot be sent by mistake.
30 automated tests cover these cases.

## Standard

The target is the AAOIFI chart in this project (classes for assets, liabilities, unrestricted
investment accounts, equity, income and expenses), built on the FAS 1 presentation. The tool maps
onto that chart and does not quote standard paragraphs. The FAS 1 check against the AAOIFI source
is recorded as an open item of the chart project.

## What was found while building

- The first reconciliation rule was wrong. With accounts held aside, the mapped part alone cannot
  balance. The rule became: the mapped difference equals minus the held-aside net.
  The change is recorded in `docs/PRE_BUILD_DECLARATION.md`.
- Before any code, 27 accounts were predicted as exceptions. The tool found all of them
  and 3 more that were not predicted:
- 1120 Investment in mutual fund units
- 2010 Borrowings from central bank
- 2190 Other liabilities
- Twelve attack tests exposed nine weaknesses (text in amounts, missing columns, an unbalanced trial
  balance, duplicate accounts, mismatched charts, stale output files). All were fixed.

## What it does not do

- It does not decide any Shariah ruling. It flags and explains; the board decides.
- It does not load anything into ERPNext or any other system.
- It does not migrate transactions, only one trial balance at a time.
- Old accounts that the new chart splits further, such as accumulated depreciation, go to the
  general account; the split is a later task.

## Licence

See `LICENSE`. Demonstration code; all rights reserved.
