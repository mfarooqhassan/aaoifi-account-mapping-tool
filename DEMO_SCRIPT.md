# Demo script (about 3 minutes)

Open the project folder in a terminal. Say the words in quotes; run the commands.

## 1. The problem (20 seconds)

"A conventional bank is converting. It has 72 accounts on its old chart. Some are ordinary,
like cash and salaries. Some are interest, which cannot simply be renamed profit. This tool
sorts the two kinds, safely."

## 2. The rules are a table (30 seconds)

Open `rules/mapping_rules.csv`. Point at one `map` row and one `exception` row.

"Every decision is one line in a file the client can read. The program itself has no account
numbers in it."

## 3. Run it (30 seconds)

```
python3 src/mapper.py
```

"Four checks, all passing: the old trial balance balances, no account was dropped, and the
mapped part plus the held-aside part add up to the old total."

## 4. What waits for a decision (40 seconds)

```
python3 src/exceptions_report.py
```

Open `data/output/exceptions_report.html`.

"These accounts were not converted. For each one: its balance, why, and where it would
probably go. The Shariah board decides. The finance team clears the last three."

## 5. Try to break it (40 seconds)

```
sed -i '/^1001,/d' rules/mapping_rules.csv
```

```
python3 src/mapper.py
```

"It refuses, says why, and removes the old results so nobody sends a stale file."

```
git checkout rules/mapping_rules.csv
```

## 6. The tests (20 seconds)

```
python3 -m unittest discover -s tests
```

"Every one of the refusals you just saw is a test."
