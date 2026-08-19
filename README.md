# Sort_Savant
![CI](https://github.com/realMNohgee/Sort_Savant/actions/workflows/ci.yml/badge.svg) ![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg) ![License](https://img.shields.io/badge/license-MIT-blue.svg)

**Advanced line sorting CLI — natural, version, date, numeric, unique.**

Zero dependencies. Pure Python stdlib. Works on Python 3.9+.

🧰 **[Tool on Hermtica Marketplace](https://hermtica.com/marketplace)**

## Quick start

```bash
# Install (single-file — just drop it in PATH)
chmod +x Sort_Savant.py

# Natural sort (file9 before file10)
echo -e "file10\nfile2\nfile9" | python3 Sort_Savant.py natural

# Sort a file
python3 Sort_Savant.py natural --input data.txt

# Reverse
python3 Sort_Savant.py natural --reverse --input data.txt
```

## Modes

| Mode       | What it does                                                    |
|------------|-----------------------------------------------------------------|
| `natural`  | Alphanumeric natural sort — `file9` before `file10`             |
| `version`  | Semantic version sort — `1.2.10` after `1.2.9`                  |
| `date`     | Auto-detects dates in each line and sorts chronologically       |
| `numeric`  | Extract and sort by numeric value (first number per line)       |
| `unique`   | Natural sort + deduplication                                    |

All modes support `--reverse` / `-r` and `--key N` / `-k N` for column-based sorting.

## Examples

### natural
```bash
$ cat files.txt
doc10.txt
doc2.txt
doc1.txt
doc20.txt

$ python3 Sort_Savant.py natural --input files.txt
doc1.txt
doc2.txt
doc10.txt
doc20.txt
```

### version
```bash
$ python3 Sort_Savant.py version
lib-1.2.10
lib-2.0.0
lib-1.2.9
^D
lib-1.2.9
lib-1.2.10
lib-2.0.0
```

### date (auto-detect format)
```bash
$ python3 Sort_Savant.py date
event 2023-01-15
log 2022-06-01
item 2024-12-31
^D
log 2022-06-01
event 2023-01-15
item 2024-12-31
```

Supports many date formats: `YYYY-MM-DD`, `DD/MM/YYYY`, `MM/DD/YYYY`,
`Jan 15, 2023`, `15 Jan 2023`, `2023-01-15T14:30:00`, `20230115`, and more.

### numeric
```bash
$ python3 Sort_Savant.py numeric
score 100
score 5
score 42
^D
score 5
score 42
score 100
```

### unique
```bash
$ python3 Sort_Savant.py unique
banana
apple
banana
cherry
apple
^D
apple
banana
cherry
```

### Column-based sorting with --key
```bash
# Sort by the second column (whitespace-delimited, 1-based)
$ python3 Sort_Savant.py numeric --key 2
item 3.14
item 1.41
item 2.71
^D
item 1.41
item 2.71
item 3.14
```

## Usage

```
sort_savant {natural,version,date,numeric,unique} [OPTIONS]

Options:
  --input, -i FILE    Read from file (default: stdin)
  --reverse, -r       Sort in descending order
  --key, -k N         Sort by whitespace-delimited column N (1-based)
  --help              Show help
  --version           Show version
```

## Requirements

- Python 3.9 or later
- No dependencies beyond the standard library

## License

MIT — see [LICENSE](LICENSE)
