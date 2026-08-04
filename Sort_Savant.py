#!/usr/bin/env python3
"""
Sort_Savant — Advanced line sorting CLI with multiple smart modes.

  natural   Alphanumeric natural sort (file9 before file10)
  version   Semantic version sort (1.2.10 after 1.2.9)
  date      Auto-detect dates in each line and sort chronologically
  numeric   Sort by numeric value in a whitespace-delimited column
  unique    Sort naturally and deduplicate

Zero dependencies. Pure Python stdlib.
"""

import argparse
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

__version__ = "1.0.0"

# ─── Date format catalogue ────────────────────────────────────────────────
# Tried in order; the first successful parse for a line wins.
_DATE_FORMATS = [
    "%Y-%m-%dT%H:%M:%S",
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%dT%H:%M",
    "%Y-%m-%d %H:%M",
    "%Y/%m/%d %H:%M:%S",
    "%Y/%m/%d %H:%M",
    "%Y-%m-%d",
    "%Y/%m/%d",
    "%d-%m-%Y",
    "%d/%m/%Y",
    "%m-%d-%Y",
    "%m/%d/%Y",
    "%d-%b-%Y",
    "%d %b %Y",
    "%d %B %Y",
    "%b %d, %Y",
    "%B %d, %Y",
    "%Y%m%d",
    "%d-%m-%y",
    "%d/%m/%y",
    "%m-%d-%y",
    "%m/%d/%y",
    "%b %d %Y",
    "%B %d %Y",
    "%Y-%m-%dT%H:%M:%S.%f",
    "%Y-%m-%d %H:%M:%S.%f",
]

# ─── Key functions ────────────────────────────────────────────────────────

def _natural_chunks(s: str):
    """Split a string into alternating text / int chunks for natural sorting."""
    return [int(c) if c.isdigit() else c.lower() for c in re.split(r"(\d+)", s)]


def natural_key(line: str, col: Optional[int] = None) -> tuple:
    """Return a sort key that sorts alphanumerically (file9 < file10)."""
    target = _pick_column(line, col)
    return tuple(_natural_chunks(target))


def version_key(line: str, col: Optional[int] = None) -> tuple:
    """Extract a semver-like version and return it as a tuple of ints."""
    target = _pick_column(line, col)
    m = re.search(r"(\d+(?:\.\d+)*)", target)
    if not m:
        return (0,)
    parts = m.group(1).split(".")
    return tuple(int(p) for p in parts)


def date_key(line: str, col: Optional[int] = None) -> datetime:
    """Auto-detect a date in the line and return a datetime (or datetime.min)."""
    target = _pick_column(line, col)

    # Collect candidate substrings: the column itself + date-shaped tokens
    candidates: list[str] = [target]
    # Also pull out date-like tokens (digits + separators + optional text months)
    tokens = re.findall(
        r"\b(?:\d{1,4}[-/.]\d{1,4}[-/.]\d{2,4}"
        r"|\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{2,4}"
        r"|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{2,4}"
        r"|\d{8}"
        r")\b",
        target or line,
        re.IGNORECASE,
    )
    candidates.extend(tokens)

    for cand in candidates:
        cand = cand.strip()
        for fmt in _DATE_FORMATS:
            try:
                return datetime.strptime(cand, fmt)
            except ValueError:
                continue

    # Last resort: scan the whole line character-by-character for any date
    for i in range(len(line)):
        for j in range(len(line), i + 5, -1):
            sub = line[i:j].strip()
            for fmt in _DATE_FORMATS:
                try:
                    return datetime.strptime(sub, fmt)
                except ValueError:
                    continue

    return datetime.min


def numeric_key(line: str, col: Optional[int] = None) -> float:
    """Extract the first number from the target column/line and return it."""
    target = _pick_column(line, col)
    numbers = re.findall(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", target)
    if numbers:
        # Use the *last* number found — typically the value when there are
        # surrounding markers
        return float(numbers[-1])
    return float("-inf")


# ─── Helpers ──────────────────────────────────────────────────────────────

def _pick_column(line: str, col: Optional[int]) -> str:
    """If *col* is set, return that whitespace-delimited column (1-based);
    otherwise return the whole line."""
    if col is None:
        return line
    parts = line.split()
    idx = col - 1
    if 0 <= idx < len(parts):
        return parts[idx]
    return ""


def _read_lines(input_path: Optional[str]) -> list[str]:
    """Read lines from *input_path* (or stdin).  Strips trailing newlines."""
    if input_path:
        with open(input_path, encoding="utf-8") as fh:
            return [line.rstrip("\n\r") for line in fh]
    return [line.rstrip("\n\r") for line in sys.stdin]


def _write_lines(lines: list[str]) -> None:
    """Write lines to stdout."""
    for line in lines:
        sys.stdout.write(line + "\n")


def _unique_keep_order(lines: list[str]) -> list[str]:
    """Deduplicate preserving first-occurrence order."""
    seen: set[str] = set()
    result: list[str] = []
    for line in lines:
        if line not in seen:
            seen.add(line)
            result.append(line)
    return result


# ─── Sort dispatchers ─────────────────────────────────────────────────────

def _sort_lines(
    lines: list[str],
    key_func,
    reverse: bool,
    col: Optional[int],
    *,
    dedupe: bool = False,
) -> list[str]:
    """Core sort: apply *key_func*, sort, optionally dedupe."""
    decorated = [(key_func(ln, col), i, ln) for i, ln in enumerate(lines)]
    decorated.sort(key=lambda x: x[0], reverse=reverse)
    result = [ln for _, _, ln in decorated]
    if dedupe:
        result = _unique_keep_order(result)
    return result


# ─── CLI ──────────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sort_savant",
        description="Advanced line sorting — natural, version, date, numeric, unique.",
    )
    parser.add_argument(
        "--version", action="version", version=f"Sort_Savant {__version__}"
    )

    sub = parser.add_subparsers(dest="mode", required=True)

    # Shared args -----------------------------------------------------------
    def add_shared(p: argparse.ArgumentParser):
        p.add_argument(
            "--input", "-i",
            type=str,
            default=None,
            help="Input file (default: read from stdin)",
        )
        p.add_argument(
            "--reverse", "-r",
            action="store_true",
            help="Sort in reverse / descending order",
        )
        p.add_argument(
            "--key", "-k",
            type=int,
            default=None,
            metavar="N",
            help="Sort by whitespace-delimited column N (1-based)",
        )

    # natural ---------------------------------------------------------------
    p_nat = sub.add_parser(
        "natural",
        help="Alphanumeric natural sort (file9 before file10)",
    )
    add_shared(p_nat)

    # version ---------------------------------------------------------------
    p_ver = sub.add_parser(
        "version",
        help="Semantic version sort (1.2.10 after 1.2.9)",
    )
    add_shared(p_ver)

    # date ------------------------------------------------------------------
    p_dt = sub.add_parser(
        "date",
        help="Auto-detect dates in each line and sort chronologically",
    )
    add_shared(p_dt)

    # numeric ---------------------------------------------------------------
    p_num = sub.add_parser(
        "numeric",
        help="Sort by numeric value (in column N, or first number in line)",
    )
    add_shared(p_num)

    # unique ----------------------------------------------------------------
    p_uniq = sub.add_parser(
        "unique",
        help="Sort naturally and deduplicate",
    )
    add_shared(p_uniq)

    return parser


def main(argv: Optional[list[str]] = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    lines = _read_lines(args.input)
    if not lines:
        return

    mode = args.mode
    reverse: bool = args.reverse
    col: Optional[int] = args.key

    if mode == "natural":
        result = _sort_lines(lines, natural_key, reverse, col)
    elif mode == "version":
        result = _sort_lines(lines, version_key, reverse, col)
    elif mode == "date":
        result = _sort_lines(lines, date_key, reverse, col)
    elif mode == "numeric":
        result = _sort_lines(lines, numeric_key, reverse, col)
    elif mode == "unique":
        result = _sort_lines(lines, natural_key, reverse, col, dedupe=True)
    else:
        parser.print_help()
        sys.exit(1)

    _write_lines(result)


if __name__ == "__main__":
    main()
