# How to read mapping_rules.csv

One row per account of the client's old chart.

| Column | Meaning |
|---|---|
| old_code, old_name | The account in the client's old chart |
| action | `map`: goes to `new_account` automatically. `exception`: not mapped; its balance is held aside |
| new_account, new_account_name | The AAOIFI account (Project 1 chart) for a `map` row |
| suggested_target, suggested_target_name | For an `exception` row only: where it would most likely go once decided. Not used by the tool |
| reason | Why this rule exists |
| shariah_review | `Yes` when the Shariah board must confirm the rule |

Only the `map` rows move balances. To change a decision, edit this file; the tool has no
mapping written inside it. Every `new_account` must exist in the Project 1 chart and be a
postable account (not a group heading); the tool refuses to run otherwise.
