# Conventional-to-AAOIFI account mapping tool

**Showcase.** A tool that moves a conventional bank's chart of accounts and trial balance onto an AAOIFI chart of accounts,
and lists every account it cannot map safely for a Shariah board to decide. File in, file out. Nothing is loaded into any system.

Demonstration client: Amwal Commercial Bank Limited (fictional, no real data).

## The business problem

A conventional bank that converts to Islamic banking holds years of accounts on its old chart, such as "Mark-up on loans" and
"Savings deposits". Someone must decide where each old account goes in the new chart. A wrong mapping puts a number in the
wrong place in the Islamic statements, and some accounts, such as interest income, cannot be mapped by a clerk at all.

The tool maps what is safe to map and refuses the rest, with a reason and a likely home.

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

Interest-based accounts do not map. Each appears in the exceptions report with the reason it was not mapped and the account
it would most likely go to once the board decides. See `sample_reports/exceptions_report.md`.

## The proof it gives

`sample_reports/reconciliation.txt` shows four checks, all passing: the old trial balance balances, no account was dropped,
the mapped difference equals minus the held-aside net, and mapped plus held aside balance together to the cent.

## Safety: what the tool refuses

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
Every decision is one line in a rule file the client can read; the program itself holds no account numbers.

## What it does not do

- It does not decide any Shariah ruling. It flags and explains; the board decides.
- It does not load anything into ERPNext or any other system.
- It does not migrate transactions, only one trial balance at a time.

## Screens

**Overview**

![Overview](screenshots/00_overview.png)

**A run: the four reconciliation checks pass**

![A run: the four reconciliation checks pass](screenshots/01_run_output.png)

**The exceptions report a Shariah board reads**

![The exceptions report a Shariah board reads](screenshots/02_exceptions_report.png)

## In this repository

| File | What it is |
|---|---|
| `sample_reports/exceptions_report.md` | The document a Shariah board reads |
| `sample_reports/reconciliation.txt` | The proof that nothing was lost |
| `CLIENT_BRIEF.md` | What the client asked for |
| `DEMO_SCRIPT.md` | A three-minute walk-through |
| `screenshots/` | The screens |

## What is not published

The tool's source, its rule file and its tests are not published here. They are delivered in a paid engagement.

## Standard

The target is an AAOIFI-style chart built on the FAS 1 presentation. The tool does not quote standard paragraphs. The FAS 1
check against the AAOIFI source is recorded as an open item.

## Rights

All rights reserved. See `LICENSE`. Enquiries: through my LinkedIn profile, linked on my GitHub profile.
