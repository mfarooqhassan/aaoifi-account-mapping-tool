# Exceptions report: Amwal Commercial Bank (fictional)

30 of the client's accounts could not be mapped safely and are held aside. Their combined balance is **Dr 20,462,411,821.00** (PKR). Nothing here has been converted; each line waits for a decision.

- **For the Shariah board:** 27 accounts need a ruling or a contract choice.
- **For the finance team:** 3 accounts need clearing or analysis, with no Shariah ruling.

## Decisions for the Shariah board

| Old code | Old account | Balance (PKR) | Why | Likely home |
|---|---|---|---|---|
| 1011 | Balances with other banks - term deposits | Dr 2,500,791,159.00 | Placement at interest. An Islamic placement contract (for example Wakalah) must replace it. | 15610 Wakalah Placements with Banks |
| 1020 | Call money lending | Dr 1,500,759,482.00 | Interbank lending at interest. No direct Islamic equivalent. | none suggested |
| 1100 | Government treasury bills | Dr 14,000,106,500.00 | Interest-bearing government paper. Government Sukuk is the likely replacement. | 15440 Government Sukuk |
| 1101 | Government bonds (PIB) | Dr 9,500,069,448.00 | Interest-bearing government paper. Government Sukuk is the likely replacement. | 15440 Government Sukuk |
| 1120 | Investment in mutual fund units | Dr 600,731,762.00 | Units in conventional funds. Only Shariah-compliant funds fit Investments in Islamic Funds. | 15710 Investments in Islamic Funds |
| 1200 | Running finance | Dr 22,000,485,853.00 | Interest-bearing running finance. Running Musharakah is the likely replacement. | 12830 Running Musharakah - Working Capital |
| 1201 | Term loans | Dr 18,000,393,144.00 | Interest-bearing term loans. Murabaha or another financing contract must replace them. | 12100 Murabaha Receivables |
| 1202 | Consumer auto loans | Dr 6,500,045,802.00 | Interest-bearing auto loans. Murabaha or Ijarah must replace them. | 12100 Murabaha Receivables |
| 1203 | Housing loans | Dr 4,200,637,572.00 | Interest-bearing housing loans. Diminishing Musharakah is the likely replacement. | 12630 Diminishing Musharakah - Real Estate |
| 1204 | Staff loans | Dr 900,697,340.00 | Staff loans. Qard Hasan - Staff fits only if no interest is charged. | 12410 Qard Hasan - Staff |
| 1205 | Credit card receivables | Dr 700,178,353.00 | Card receivables carry interest or fees. The contract type must be decided. | none suggested |
| 1300 | Bills discounted and purchased | Dr 2,100,361,304.00 | Discounting is interest-based. An Islamic alternative must be chosen. | none suggested |
| 1500 | Accrued mark-up receivable | Dr 1,900,496,029.00 | Accrued mark-up is interest. It must not become profit receivable without a ruling. | 13120 Profit Receivable on Investments |
| 2002 | Savings deposits | Cr 30,000,088,467.00 | Interest-bearing savings. The depositor contract (Wadiah or Mudarabah) must be chosen; Mudarabah savings sit in a different class. | 21140 Wadiah Savings Accounts |
| 2003 | Fixed deposits | Cr 21,000,553,699.00 | Interest-bearing fixed deposits. They must be split by term into Mudarabah term accounts. | 31120 Mudarabah Term Accounts - 3 Months |
| 2004 | Call deposits | Cr 1,500,512,238.00 | Interest-bearing call deposits. The deposit contract must be chosen. | 31160 Wakalah Investment Accounts - Unrestricted |
| 2010 | Borrowings from central bank | Cr 2,500,147,670.00 | Borrowing from the central bank at interest. The replacement facility must be agreed. | 22230 Due to Central Bank - Islamic Liquidity Facility |
| 2011 | Borrowings under repurchase agreements | Cr 3,000,457,841.00 | Repo borrowing at interest. No direct Islamic equivalent. | 22220 Commodity Murabaha Funding from Banks |
| 2012 | Subordinated debt (term finance certificates) | Cr 1,800,552,438.00 | Subordinated debt at interest. A subordinated Sukuk would replace it. | 22320 Sukuk Payable - Subordinated |
| 2100 | Accrued mark-up payable | Cr 1,100,258,418.00 | Accrued mark-up payable is interest. A ruling is needed on its treatment. | 31210 Accrued Profit Payable to Investment Account Holders |
| 4001 | Mark-up on loans and advances | Cr 4,600,528,966.00 | Mark-up on loans is interest. It must not become profit without a ruling. | 51100 Murabaha Profit Income |
| 4002 | Mark-up on investments | Cr 2,600,025,771.00 | Mark-up on investments is interest. It must not become profit without a ruling. | 52100 Sukuk Income |
| 4003 | Mark-up on placements with banks | Cr 310,153,127.00 | Mark-up on placements is interest. It must not become profit without a ruling. | 52700 Income from Placements with Banks |
| 4015 | Penalty on late payment by customers | Cr 38,134,387.00 | Late-payment penalty. A ruling is needed; delay charges for charity is the likely home. | 53910 Delay Charge Receipts for Charity |
| 5001 | Mark-up on deposits | Dr 4,300,479,427.00 | Mark-up on deposits is interest. It must not become a profit return without a ruling. | 61100 Return on Unrestricted Investment Accounts |
| 5002 | Mark-up on borrowings | Dr 520,090,995.00 | Mark-up on borrowings is interest. It must not become a profit return without a ruling. | 61500 Return on Funding from Banks |
| 5017 | Insurance premium (conventional) | Dr 55,475,564.00 | Conventional insurance premium. Takaful is the alternative; a decision is needed. | none suggested |

## Actions for the finance team

| Old code | Old account | Balance (PKR) | What is needed |
|---|---|---|---|
| 1598 | Suspense - unreconciled items | Dr 12,978,898.00 | Unreconciled items. A person must clear them before anything is mapped. |
| 2190 | Other liabilities | Cr 380,953,789.00 | The new chart has no general other-liabilities account. The balance must be analysed first. |
| 2199 | Suspense payable | nil | Suspense payable. A person must clear it before anything is mapped. |

## Predicted before building versus found

Stage 2 declared 27 accounts as likely exceptions, before any code existed.

- Declared and found: 27
- Found but not declared: 3
- Declared but not found: 0

Found but not declared:

- 1120 Investment in mutual fund units: Units in conventional funds. Only Shariah-compliant funds fit Investments in Islamic Funds.
- 2010 Borrowings from central bank: Borrowing from the central bank at interest. The replacement facility must be agreed.
- 2190 Other liabilities: The new chart has no general other-liabilities account. The balance must be analysed first.

## Reconciliation

- [PASS] Old trial balance balances: debits 105,493,312,976.00 credits 105,493,312,976.00
- [PASS] Every old account mapped or held aside, none dropped: 42 mapped + 30 held = 72 accounts
- [PASS] Mapped difference equals minus the held-aside net: mapped net -20,462,411,821.00 held net 20,462,411,821.00
- [PASS] Mapped plus held aside balance together: sum 0.00
