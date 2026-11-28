#!/usr/bin/env python3
"""Generate per-language word tables from spec/data.

Usage:
    python codegen/generate.py           # write all generated files
    python codegen/generate.py --check   # exit 1 if any generated file is stale

The data files in spec/data are the single source of truth for every Bangla
string. Never edit the generated files by hand.
"""
from __future__ import annotations

import argparse
import json
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "spec" / "data"
HEADER = "AUTO-GENERATED from spec/data by codegen/generate.py — do not edit."


# --------------------------------------------------------------------------- #
# Load and validate
# --------------------------------------------------------------------------- #
def _load(name: str):
    with open(DATA / name, encoding="utf-8") as f:
        return json.load(f)


def _check_nfc(obj, where: str) -> None:
    if isinstance(obj, str):
        if unicodedata.normalize("NFC", obj) != obj:
            raise SystemExit(f"{where}: {obj!r} is not NFC-normalized")
    elif isinstance(obj, list):
        for i, x in enumerate(obj):
            _check_nfc(x, f"{where}[{i}]")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            _check_nfc(v, f"{where}.{k}")


def load_tables() -> dict:
    nums = _load("numbers_0_99.json")
    units = _load("units.json")
    digits = _load("digits.json")
    ords = _load("ordinals.json")
    date = _load("date.json")
    cur = _load("currency.json")
    for name, obj in [("numbers_0_99", nums), ("units", units), ("digits", digits),
                      ("ordinals", ords), ("date", date), ("currency", cur)]:
        _check_nfc(obj, name)

    colloquial = nums["colloquial"]
    if len(colloquial) != 100 or not all(isinstance(w, str) and w for w in colloquial):
        raise SystemExit("numbers_0_99.colloquial must be 100 non-empty strings")
    formal = list(colloquial)
    for k, v in (nums.get("formal") or {}).items():
        formal[int(k)] = v

    if len(digits["bn"]) != 10 or len(digits["en"]) != 10:
        raise SystemExit("digits.json must have 10 digits per script")
    if len(ords["words"]) != 10 or len(ords["short"]) != 10:
        raise SystemExit("ordinals.json must have 10 words and 10 short forms")
    if len(date["months"]) != 12 or len(date["month_days"]) != 12:
        raise SystemExit("date.json must have 12 months")
    if units["hundred"].get("join") != "attach":
        raise SystemExit("only hundred.join == 'attach' is supported")

    suffix_short, suffix_spoken = [""] * 32, [""] * 32
    for rule in date["suffix_rules"]:
        for d in range(rule["from"], rule["to"] + 1):
            suffix_short[d] = rule["short"]
            suffix_spoken[d] = rule["spoken"] or ""
    spoken = [""] * 5
    for k, v in date["spoken_days"].items():
        spoken[int(k)] = v
    if any(not s for s in suffix_short[1:]):
        raise SystemExit("date.json suffix_rules must give a short suffix for days 1..31")
    if any(not suffix_spoken[d] for d in range(5, 32)) or any(not spoken[d] for d in range(1, 5)):
        raise SystemExit("date.json needs spoken_days for 1..4 and spoken suffixes for 5..31")

    return {
        "NUMBERS": colloquial,
        "NUMBERS_FORMAL": formal,
        "HUNDRED_COLLOQUIAL": units["hundred"]["colloquial"],
        "HUNDRED_FORMAL": units["hundred"]["formal"],
        "THOUSAND": units["thousand"],
        "LAKH": units["lakh"],
        "CRORE": units["crore"],
        "ZERO": units["zero"],
        "POINT": units["point"],
        "NEGATIVE_FORMAL": units["negative"]["formal"],
        "NEGATIVE_COLLOQUIAL": units["negative"]["colloquial"],
        "BN_DIGITS": digits["bn"],
        "ORDINALS": ords["words"],
        "ORDINALS_SHORT": ords["short"],
        "ORDINAL_SUFFIX": ords["suffix"],
        "MONTHS": date["months"],
        "MONTH_DAYS": date["month_days"],
        "SPOKEN_DAYS": spoken,
        "DAY_SUFFIX_SHORT": suffix_short,
        "DAY_SUFFIX_SPOKEN": suffix_spoken,
        "TAKA": cur["taka"],
        "PAISA": cur["paisa"],
        "CHEQUE_SUFFIX": cur["cheque_suffix"],
    }


def spec_version() -> str:
    return (ROOT / "spec" / "VERSION").read_text(encoding="utf-8").strip()


# --------------------------------------------------------------------------- #
# Emitters
# --------------------------------------------------------------------------- #
def _q(s: str) -> str:
    """Double-quoted string literal valid in Python, JS, PHP and C#."""
    return json.dumps(s, ensure_ascii=False)


def _php_q(s: str) -> str:
    return "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'"


def _cpp_q(s: str) -> str:
    out = []
    for b in s.encode("utf-8"):
        if b >= 0x80:
            out.append("\\%03o" % b)   # octal escapes are at most 3 digits: no greedy-hex pitfall
        elif chr(b) in '"\\':
            out.append("\\" + chr(b))
        else:
            out.append(chr(b))
    return '"' + "".join(out) + '"'


def emit_python(t: dict, ver: str) -> str:
    lines = [f"# {HEADER}", "# fmt: off", "from typing import Tuple", "",
             f'SPEC_VERSION = "{ver}"', ""]
    for k, v in t.items():
        if isinstance(v, list):
            items = ", ".join(_q(x) if isinstance(x, str) else str(x) for x in v)
            typ = "str" if isinstance(v[0], str) else "int"
            lines.append(f"{k}: Tuple[{typ}, ...] = ({items},)")
        else:
            lines.append(f"{k} = {_q(v)}")
    return "\n".join(lines) + "\n"


def emit_ts(t: dict, ver: str) -> str:
    lines = [f"// {HEADER}", "/* eslint-disable */", "",
             f'export const SPEC_VERSION = "{ver}";', ""]
    for k, v in t.items():
        if isinstance(v, list):
            items = ", ".join(_q(x) if isinstance(x, str) else str(x) for x in v)
            typ = "string" if isinstance(v[0], str) else "number"
            lines.append(f"export const {k}: readonly {typ}[] = [{items}];")
        else:
            lines.append(f"export const {k} = {_q(v)};")
    return "\n".join(lines) + "\n"


def emit_php(t: dict, ver: str) -> str:
    lines = ["<?php", "", f"// {HEADER}", "", "declare(strict_types=1);", "",
             "namespace Ediphas\\BnSpellNum;", "", "/** @internal */", "final class Tables", "{",
             f"    public const SPEC_VERSION = '{ver}';", ""]
    for k, v in t.items():
        if isinstance(v, list):
            items = ", ".join(_php_q(x) if isinstance(x, str) else str(x) for x in v)
            lines.append(f"    public const {k} = [{items}];")
        else:
            lines.append(f"    public const {k} = {_php_q(v)};")
    lines.append("}")
    return "\n".join(lines) + "\n"


def emit_csharp(t: dict, ver: str) -> str:
    lines = [f"// <auto-generated>", f"// {HEADER}", "// </auto-generated>", "",
             "namespace Ediphas.BnSpellNum", "{", "    internal static class Tables", "    {",
             f'        internal const string SpecVersion = "{ver}";', ""]
    for k, v in t.items():
        if isinstance(v, list):
            items = ", ".join(_q(x) if isinstance(x, str) else str(x) for x in v)
            typ = "string" if isinstance(v[0], str) else "int"
            lines.append(f"        internal static readonly {typ}[] {k} = {{ {items} }};")
        else:
            lines.append(f"        internal const string {k} = {_q(v)};")
    lines += ["    }", "}"]
    return "\n".join(lines) + "\n"


def emit_cpp(t: dict, ver: str) -> str:
    lines = [f"// {HEADER}", "// Strings are UTF-8, written as octal escapes so the header is pure ASCII.",
             "#ifndef BNSPELLNUM_TABLES_HPP", "#define BNSPELLNUM_TABLES_HPP", "",
             "namespace bnspellnum {", "namespace tables {", "",
             f'inline constexpr const char* SPEC_VERSION = "{ver}";', ""]
    for k, v in t.items():
        if isinstance(v, list):
            if isinstance(v[0], str):
                items = ", ".join(_cpp_q(x) for x in v)
                lines.append(f"inline constexpr const char* {k}[{len(v)}] = {{{items}}};")
            else:
                items = ", ".join(str(x) for x in v)
                lines.append(f"inline constexpr int {k}[{len(v)}] = {{{items}}};")
        else:
            lines.append(f"inline constexpr const char* {k} = {_cpp_q(v)};")
    lines += ["", "}  // namespace tables", "}  // namespace bnspellnum", "",
              "#endif  // BNSPELLNUM_TABLES_HPP"]
    return "\n".join(lines) + "\n"


TARGETS = {
    "packages/python/src/bnspellnum/_tables.py": emit_python,
    "packages/js/src/tables.ts": emit_ts,
    "packages/php/src/Tables.php": emit_php,
    "packages/csharp/src/BnSpellNum/Tables.g.cs": emit_csharp,
    "packages/cpp/include/bnspellnum/tables.hpp": emit_cpp,
}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="fail if generated files are out of date")
    args = ap.parse_args()

    tables, ver = load_tables(), spec_version()
    stale = []
    for rel, emit in TARGETS.items():
        path = ROOT / rel
        content = emit(tables, ver)
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current == content:
            continue
        if args.check:
            stale.append(rel)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(content)
            print(f"wrote {rel}")
    if stale:
        print("Generated files are out of date. Run: python codegen/generate.py", file=sys.stderr)
        for rel in stale:
            print(f"  {rel}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
