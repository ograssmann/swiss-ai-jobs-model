"""Command line: swiss-ai-jobs run | parameters"""
from __future__ import annotations

import argparse
import csv
import sys
from dataclasses import fields
from pathlib import Path

from .model import JOBS, Parameters, gap_percent, run


# Turns the text from the terminal into a value: "true" -> True, "2" -> 2, "0.5" -> 0.5
def _value(text: str):
    if text.lower() in ("true", "false"):
        return text.lower() == "true"
    v = float(text)
    return int(v) if v.is_integer() else v


# Shows a table in the terminal, or saves it as a CSV file if a path is given.
def _write(rows: list[list], path: str | None) -> None:
    if path:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", newline="", encoding="utf-8") as f:
            csv.writer(f, lineterminator="\n").writerows(rows)
        print(f"saved: {path}")
        return
    width = max(len(str(r[0])) for r in rows) + 2
    for r in rows:
        print(str(r[0]).ljust(width) + "".join(str(c).rjust(max(10, len(str(h)) + 2)) for c, h in zip(r[1:], rows[0][1:])))


# The two commands: "run" calculates one scenario, "parameters" shows all assumptions.
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="swiss-ai-jobs", description=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)
    a = sub.add_parser("run", help="one run, with your own parameters")
    a.add_argument("--set", nargs="*", default=[], metavar="NAME=VALUE", help="for example ai_speed=2 immigration=30")
    a.add_argument("--csv")
    sub.add_parser("parameters", help="list all parameters and their expected values")
    o = ap.parse_args(argv)

    if o.command == "parameters":
        _write([["parameter", "expected"]] + [[f.name, f.default] for f in fields(Parameters)], None)
        return 0
    # Read the values after --set, for example ai_speed=2. An unknown name stops the program with a clear message.
    names = {f.name for f in fields(Parameters)}
    changes = {}
    for item in o.set:
        k, _, v = item.partition("=")
        if k not in names or not v:
            ap.error(f"unknown parameter or missing value: {item} (see: swiss-ai-jobs parameters)")
        changes[k] = _value(v)
    # Calculate, then build the table: one line for each profession, one column for each year.
    res = run(**changes)
    table = [gap_percent(r) for r in res]
    rows = [["Gap, % of today's jobs"] + [r.year for r in res]]
    rows += [[n] + [f"{t[n]:.1f}" for t in table] for n in table[0]]
    rows.append(["All professions"] + [f"{100 * r.balance / JOBS:.1f}" for r in res])
    _write(rows, o.csv)
    return 0


if __name__ == "__main__":
    sys.exit(main())
