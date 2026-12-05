# Pre-Build Declaration: Project 2, account mapping tool

Written before any engine code. If the build later disagrees with this page, we explain why.

## What we promise
For every account in the client's old chart, exactly one of two outcomes:
1. it is mapped to one account of the Project 1 AAOIFI chart by a written rule, or
2. it appears in the exceptions report with a reason, and its balance is held aside.

## Inputs
| File | What it is |
|---|---|
| data/input/conventional_chart.csv | The client's old chart (72 accounts, 4-digit codes) |
| data/input/trial_balance.csv | The client's year-end trial balance in PKR |
| data/input/aaoifi_chart_p01.csv | Project 1 chart, copied from `noor_chart_of_accounts.csv`: 347 rows, of which 304 are postable accounts (the rest are group headings) |

The Project 1 chart is read here, never changed.

## Project 1 chart profile
Codes are 5-digit: yes. Duplicate codes: none.

| Root type | Postable accounts |
|---|---|
| Asset | 104 |
| Equity | 30 |
| Expense | 65 |
| Income | 43 |
| Liability | 62 |

## Standard
FAS 1 (presentation) enters this project only through the Project 1 chart. The tool
does not quote FAS paragraphs; it maps onto the classes and statement routing already
in the chart. The FAS 1 check against the AAOIFI source stays an open item of Project 1
and is not repeated here.

## Gate: all of these must hold
1. Every old account is mapped or in the exceptions report; none is dropped.
2. Mapped debits equal mapped credits.
3. Mapped total plus held-aside total equals the old trial balance total, to the rupee.
4. The rule file is the only place a mapping lives; no mapping is written in code.
5. Running the tool twice on the same files gives identical output.
6. Every new account code used exists in the Project 1 chart.
7. Tests pass on a clean checkout.

## Out of scope
Loading into ERPNext. Shariah rulings (the tool flags, the board decides). Transaction migration (Project 10).

## Expected exceptions, declared before building
These old accounts look like they need a human decision. In Stage 5 the tool's real
exceptions report is compared with this table.

| Old code | Old account | Why we expect a decision |
|---|---|---|
| 1011 | Balances with other banks - term deposits | Placement at interest. Needs an Islamic placement contract. |
| 1020 | Call money lending | Interbank lending at interest. No direct Islamic equivalent. |
| 1100 | Government treasury bills | Interest-bearing government paper. Needs an Islamic instrument. |
| 1101 | Government bonds (PIB) | Interest-bearing government paper. Needs an Islamic instrument. |
| 1200 | Running finance | Interest-bearing lending. Needs an Islamic financing contract (for example Murabaha or Musharakah). |
| 1201 | Term loans | Interest-bearing lending. Needs an Islamic financing contract. |
| 1202 | Consumer auto loans | Interest-bearing lending. Needs an Islamic financing contract. |
| 1203 | Housing loans | Interest-bearing lending. Needs an Islamic financing contract. |
| 1204 | Staff loans | Interest-bearing lending. Needs an Islamic financing contract. |
| 1205 | Credit card receivables | Credit card receivables carry interest or fees. Contract type must be decided. |
| 1300 | Bills discounted and purchased | Discounting is interest-based. Needs an Islamic alternative. |
| 1500 | Accrued mark-up receivable | Interest-based income or expense. The tool must not turn it into profit; the Shariah board decides. |
| 1598 | Suspense - unreconciled items | Unidentified items. A person must clear them before mapping. |
| 2002 | Savings deposits | Interest-bearing deposit. Must be split by Islamic deposit contract (for example Qard or Mudarabah). |
| 2003 | Fixed deposits | Interest-bearing deposit. Must be split by Islamic deposit contract. |
| 2004 | Call deposits | Interest-bearing deposit. Must be split by Islamic deposit contract. |
| 2011 | Borrowings under repurchase agreements | Repo borrowing at interest. No direct Islamic equivalent. |
| 2012 | Subordinated debt (term finance certificates) | Subordinated debt at interest. Needs a decision on the replacement instrument. |
| 2100 | Accrued mark-up payable | Interest-based income or expense. The tool must not turn it into profit; the Shariah board decides. |
| 2199 | Suspense payable | Unidentified items. A person must clear them before mapping. |
| 4001 | Mark-up on loans and advances | Interest-based income or expense. The tool must not turn it into profit; the Shariah board decides. |
| 4002 | Mark-up on investments | Interest-based income or expense. The tool must not turn it into profit; the Shariah board decides. |
| 4003 | Mark-up on placements with banks | Interest-based income or expense. The tool must not turn it into profit; the Shariah board decides. |
| 4015 | Penalty on late payment by customers | Late-payment penalty income. A Shariah ruling is needed on where it goes. |
| 5001 | Mark-up on deposits | Interest-based income or expense. The tool must not turn it into profit; the Shariah board decides. |
| 5002 | Mark-up on borrowings | Interest-based income or expense. The tool must not turn it into profit; the Shariah board decides. |
| 5017 | Insurance premium (conventional) | Conventional insurance. Takaful is the alternative; a decision is needed. |

## Amendment 1 (Stage 3): found while writing the rules

**Gate 2 was wrong and is replaced.** It said mapped debits equal mapped credits. With
30 accounts held aside, the mapped part alone cannot balance, because the held-aside
balances carry debits and credits of their own. The corrected gate: *mapped debits minus
mapped credits equals minus the net of the held-aside accounts, to the rupee, and mapped plus
held-aside together balance.* Gate 3 stays as it is.

**Rule file result.** 72 old accounts: 42 map, 30 are exceptions.

**Exceptions that Stage 2 did not predict** (found when the rules were written):
- 1120 Investment in mutual fund units
- 2010 Borrowings from central bank
- 2190 Other liabilities

**Declared in Stage 2 but not exceptions in the rule file:**
- none

Stage 5 compares the tool's real exceptions report with this rule file.
