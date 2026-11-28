#!/usr/bin/env python3
"""Build the documentation website in docs/ (served by GitHub Pages).

    cd packages/js && npm ci && npm run build && cd ../.. && python docs/build.py

Writes docs/*.html and copies the browser build of the JS package to
docs/assets/bnspellnum.js for the playground. The HTML is generated so that
the header, navigation and version numbers stay consistent across pages.
"""
from __future__ import annotations

import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
REPO = "https://github.com/ediphasLabs/bnspellnum"
SPEC_VERSION = (ROOT / "spec/VERSION").read_text(encoding="utf-8").strip()
JS_VERSION = json.loads((ROOT / "packages/js/package.json").read_text(encoding="utf-8"))["version"]
CPP_VERSION = re.search(r"project\(bnspellnum VERSION ([0-9.]+)", (ROOT / "packages/cpp/CMakeLists.txt").read_text(encoding="utf-8")).group(1)

LANGS = [
    ("python", "Python", "python.html"),
    ("js", "JavaScript / TS", "javascript.html"),
    ("php", "PHP", "php.html"),
    ("csharp", "C#", "csharp.html"),
    ("cpp", "C++", "cpp.html"),
]

INSTALL = {
    "python": ("bash", "pip install bnspellnum"),
    "js": ("bash", "npm install bnspellnum"),
    "php": ("bash", "composer require ediphas/bnspellnum"),
    "csharp": ("bash", "dotnet add package BnSpellNum"),
    "cpp": ("bash", f"curl -L {REPO}/releases/download/cpp-v{CPP_VERSION}/bnspellnum-cpp-{CPP_VERSION}.tar.gz | tar xz"),
}

QUICK = {
    "python": """import bnspellnum as bn

bn.words(1250000)                  # বারো লাখ পঞ্চাশ হাজার
bn.currency("1250.50")             # এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা
bn.year(1971)                      # উনিশশো একাত্তর
bn.date(28, 11)                    # আঠাশে নভেম্বর
bn.ordinal(21)                     # একুশতম
bn.to_bn_digits("2026")            # ২০২৬""",
    "js": """import { words, currency, year, date, ordinal, toBnDigits } from "bnspellnum";

words(1250000);                    // বারো লাখ পঞ্চাশ হাজার
currency("1250.50");               // এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা
year(1971);                        // উনিশশো একাত্তর
date(28, 11);                      // আঠাশে নভেম্বর
ordinal(21);                       // একুশতম
toBnDigits("2026");                // ২০২৬""",
    "php": """use Ediphas\\BnSpellNum\\BnSpellNum;

BnSpellNum::words(1250000);        // বারো লাখ পঞ্চাশ হাজার
BnSpellNum::currency('1250.50');   // এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা
BnSpellNum::year(1971);            // উনিশশো একাত্তর
BnSpellNum::date(28, 11);          // আঠাশে নভেম্বর
BnSpellNum::ordinal(21);           // একুশতম
BnSpellNum::toBnDigits('2026');    // ২০২৬""",
    "csharp": """using Ediphas.BnSpellNum;

BnSpell.Words(1250000);            // বারো লাখ পঞ্চাশ হাজার
BnSpell.Currency(1250.50m);        // এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা
BnSpell.Year(1971);                // উনিশশো একাত্তর
BnSpell.Date(28, 11);              // আঠাশে নভেম্বর
BnSpell.Ordinal(21);               // একুশতম
BnSpell.ToBnDigits("2026");        // ২০২৬""",
    "cpp": """#include <bnspellnum/bnspellnum.hpp>
namespace bn = bnspellnum;

bn::words(1250000);                // বারো লাখ পঞ্চাশ হাজার
bn::currency("1250.50");           // এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা
bn::year(1971);                    // উনিশশো একাত্তর
bn::date(28, 11);                  // আঠাশে নভেম্বর
bn::ordinal(21);                   // একুশতম
bn::to_bn_digits("2026");          // ২০২৬""",
}
CODE_LANG = {"python": "python", "js": "ts", "php": "php", "csharp": "csharp", "cpp": "cpp"}


# --------------------------------------------------------------------------- #
# HTML helpers
# --------------------------------------------------------------------------- #
_BN = re.compile(r"[ঀ-৿][ঀ-৿‌‍ ]*[ঀ-৿]|[ঀ-৿]")
_COMMENT = re.compile(r"(?m)(^|\s)(#(?!include)|//)(.*)$")


def code(src: str, lang: str = "") -> str:
    """A code block with comments dimmed and Bangla output highlighted."""
    out = html.escape(src.strip("\n"), quote=False)
    out = _COMMENT.sub(lambda m: f'{m.group(1)}<span class="c">{m.group(2)}{m.group(3)}</span>', out)
    out = _BN.sub(lambda m: f'<span class="bnout">{m.group(0)}</span>', out)
    return f'<div class="code"><pre data-lang="{lang}"><code>{out}</code></pre></div>'


def tabs(panels: list[tuple[str, str, str]]) -> str:
    """panels: (key, label, inner_html). The selected language is remembered across pages."""
    btns = "".join(f'<button type="button" role="tab" data-key="{k}">{html.escape(lbl)}</button>' for k, lbl, _ in panels)
    body = "".join(f'<div class="panel" role="tabpanel" data-key="{k}">{inner}</div>' for k, _, inner in panels)
    return f'<div class="tabs"><div class="tablist" role="tablist">{btns}</div>{body}</div>'


def table(head: list[str], rows: list[list[str]]) -> str:
    th = "".join(f"<th>{h}</th>" for h in head)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tbl"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def bn(s: str) -> str:
    return f'<span class="bn">{s}</span>'


GH_ICON = ('<svg width="22" height="22" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M8 0C3.58 0 0 3.58 0 8c0 '
           '3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15'
           '-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82'
           '-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08'
           ' 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 '
           '0016 8c0-4.42-3.58-8-8-8z"/></svg>')


def page(filename: str, title: str, description: str, body: str, *, playground: bool = False) -> None:
    nav_items = [("index.html", "Home"), ("reference.html", "Reference")] + [(f, l) for _, l, f in LANGS]
    nav = "".join(f'<a href="{f}"{" class=on" if f == filename else ""}>{html.escape(l)}</a>' for f, l in nav_items)
    full_title = "bnspellnum — Bangla number words" if filename == "index.html" else f"{title} · bnspellnum"
    scripts = '<script src="assets/bnspellnum.js"></script>' if playground else ""
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full_title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta property="og:title" content="{html.escape(full_title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta name="theme-color" content="#0b6e4f">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%230b6e4f'/%3E%3Ctext x='16' y='23' font-size='20' text-anchor='middle' fill='white' font-family='sans-serif'%3E%E0%A7%A7%3C/text%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&family=Noto+Sans+Bengali:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
<header class="top"><div class="top-in">
  <a class="brand" href="index.html"><span class="logo">১</span>bnspellnum</a>
  <nav class="nav">{nav}</nav>
  <a class="gh" href="{REPO}" aria-label="GitHub repository">{GH_ICON}</a>
</div></header>
{body}
<footer class="foot"><div class="wrap">
  <span>bnspellnum · spec {SPEC_VERSION} · MIT © Ediphas Labs</span>
  <span><a href="{REPO}">GitHub</a> · <a href="{REPO}/blob/main/spec/SPEC.md">Specification</a> · <a href="{REPO}/issues/new?template=spelling.yml">Report a spelling</a></span>
</div></footer>
{scripts}
<script src="assets/site.js"></script>
</body>
</html>
"""
    (DOCS / filename).write_text(doc, encoding="utf-8")
    print(f"wrote docs/{filename}")


def doc_page(filename: str, title: str, description: str, lede: str, sections: list[tuple[str, str, str]]) -> None:
    """sections: (id, heading, inner_html)."""
    toc = "".join(f'<a href="#{sid}">{html.escape(h)}</a>' for sid, h, _ in sections)
    content = "".join(f'<h2 id="{sid}">{html.escape(h)}</h2>{inner}' for sid, h, inner in sections)
    body = f"""<div class="doc">
  <aside class="toc"><h4>On this page</h4>{toc}</aside>
  <article><h1>{html.escape(title)}</h1><p class="lede">{lede}</p>{content}</article>
</div>"""
    page(filename, title, description, body)


# --------------------------------------------------------------------------- #
# Home
# --------------------------------------------------------------------------- #
def build_home() -> None:
    install_tabs = tabs([(k, l, code(INSTALL[k][1], "bash")) for k, l, _ in LANGS])
    quick_tabs = tabs([(k, l, code(QUICK[k], CODE_LANG[k])) for k, l, _ in LANGS])
    lang_cards = "".join(
        f'<a class="lang" href="{f}"><strong>{html.escape(l)}</strong><code>{html.escape(INSTALL[k][1] if k != "cpp" else "header-only · C++17")}</code></a>'
        for k, l, f in LANGS
    )
    features = [
        ("Identical everywhere", "All five packages pass the same 719 shared test vectors, so your backend and frontend always agree."),
        ("One source of truth", "Every Bangla word lives in one set of data files and is generated into each package. No hand-typed tables."),
        ("Zero dependencies", "Nothing to compile, nothing to pull in. pip, npm, Composer, NuGet, or a single C++ header."),
        ("Any size", "Works on digit strings, so এক লাখ কোটি and beyond work in every language without big-integer libraries."),
        ("Real-world input", "Bangla digits, Indian or Western comma grouping, whitespace, exact decimals, and clear errors."),
        ("Money done right", "Taka and paisa with half-up rounding and cheque-style মাত্র. Floats are rejected, so nothing drifts."),
    ]
    feat = "".join(f'<div class="card"><h3>{h}</h3><p>{p}</p></div>' for h, p in features)
    ticker = "".join(f"<span><b>{i}</b>{o}</span>" for i, o in [
        ("1250000", "বারো লাখ পঞ্চাশ হাজার"), ("1971", "উনিশশো একাত্তর"), ("28/11", "আঠাশে নভেম্বর"),
        ("৳1250.50", "এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা"), ("21st", "একুশতম"), ("2026", "২০২৬"),
    ])
    playground = """
<div class="play">
  <div class="pg"><h3>Words <code>words()</code></h3>
    <div class="row"><input type="text" id="w-in" value="1250000" aria-label="Number">
      <select id="w-style" aria-label="Style"><option value="colloquial">শো · colloquial</option><option value="formal">শত · formal</option></select>
      <label><input type="checkbox" id="w-minus"> মাইনাস</label></div>
    <div class="out" id="w-out"><span></span></div></div>
  <div class="pg"><h3>Currency <code>currency()</code></h3>
    <div class="row"><input type="text" id="c-in" value="1250.50" aria-label="Amount">
      <select id="c-style" aria-label="Style"><option value="colloquial">শো</option><option value="formal">শত</option></select>
      <label><input type="checkbox" id="c-cheque"> cheque (মাত্র)</label></div>
    <div class="out" id="c-out"><span></span></div></div>
  <div class="pg"><h3>Year <code>year()</code></h3>
    <div class="row"><input type="text" id="y-in" value="1971" aria-label="Year">
      <select id="y-mode" aria-label="Mode"><option value="auto">auto</option><option value="cardinal">cardinal</option></select></div>
    <div class="out" id="y-out"><span></span></div></div>
  <div class="pg"><h3>Date <code>date()</code></h3>
    <div class="row"><input type="number" id="d-day" value="28" min="1" max="31" aria-label="Day">
      <input type="number" id="d-month" value="11" min="1" max="12" aria-label="Month">
      <input type="number" id="d-year" placeholder="year" aria-label="Year (optional)">
      <select id="d-style" aria-label="Style"><option value="spoken">spoken</option><option value="short">short</option></select></div>
    <div class="out" id="d-out"><span></span></div></div>
  <div class="pg"><h3>Ordinal <code>ordinal()</code></h3>
    <div class="row"><input type="text" id="o-in" value="21" aria-label="Number">
      <label><input type="checkbox" id="o-short"> short (২১তম)</label></div>
    <div class="out" id="o-out"><span></span></div></div>
  <div class="pg"><h3>Digits <code>toBnDigits()</code></h3>
    <div class="row"><input type="text" id="g-in" value="Invoice 2026-11-28" aria-label="Text">
      <select id="g-dir" aria-label="Direction"><option value="bn">0-9 → ০-৯</option><option value="en">০-৯ → 0-9</option></select></div>
    <div class="out" id="g-out"><span></span></div></div>
</div>"""
    body = f"""
<section class="hero"><div class="wrap">
  <span class="eyebrow">spec {SPEC_VERSION} · 5 languages · MIT</span>
  <h1>Spell out numbers in Bangla</h1>
  <p>One specification, five languages, identical output. Words, taka and paisa, ordinals, years, dates and digits for Python, JavaScript, PHP, C# and C++.</p>
  <div class="cta"><a class="btn primary" href="#install">Get started</a><a class="btn" href="#playground">Try it live</a><a class="btn" href="{REPO}">GitHub</a></div>
  <div class="ticker">{ticker}</div>
</div></section>

<section class="band" id="install"><div class="wrap">
  <h2>Install</h2><p class="sub">Pick your language. Every package has the same functions and gives the same output.</p>
  {install_tabs}
  {quick_tabs}
</div></section>

<section class="band" id="playground"><div class="wrap">
  <h2>Playground</h2><p class="sub">This runs the real JavaScript package in your browser. Try Bangla digits like ১২,৫০,০০০, decimals, or numbers with 25 digits.</p>
  {playground}
</div></section>

<section class="band"><div class="wrap">
  <h2>Why bnspellnum</h2><p class="sub">Bangla number words are irregular: every number from 0 to 99 has its own word, and years, dates and money are each read differently.</p>
  <div class="grid">{feat}</div>
</div></section>

<section class="band"><div class="wrap">
  <h2>Packages</h2><p class="sub">Each package has its own guide with types, options and errors. The <a href="reference.html">reference</a> covers behaviour shared by all of them.</p>
  <div class="langs">{lang_cards}</div>
</div></section>
"""
    page("index.html", "Home", "Spell out numbers in Bangla in Python, JavaScript, PHP, C# and C++: words, taka/paisa, ordinals, years, dates.", body, playground=True)


# --------------------------------------------------------------------------- #
# Reference (shared behaviour)
# --------------------------------------------------------------------------- #
def build_reference() -> None:
    api = table(
        ["Function", "Python / C++", "JS / TS", "PHP", "C#"],
        [
            ["Cardinal", "<code>words(n, style, negative_style)</code>", "<code>words(n, {style, negativeStyle})</code>", "<code>words($n, $style, $negativeStyle)</code>", "<code>Words(n, Style, Style)</code>"],
            ["Ordinal", "<code>ordinal(n, short)</code>", "<code>ordinal(n, {short})</code>", "<code>ordinal($n, $short)</code>", "<code>Ordinal(n, shortForm)</code>"],
            ["Year", "<code>year(n, mode)</code>", "<code>year(n, {mode})</code>", "<code>year($n, $mode)</code>", "<code>Year(n, YearMode)</code>"],
            ["Date", "<code>date(day, month, year, style)</code>", "<code>date(day, month, {year, style})</code>", "<code>date($d, $m, $year, $style)</code>", "<code>Date(day, month, year, DateStyle)</code>"],
            ["Currency", "<code>currency(amount, cheque, style)</code>", "<code>currency(amount, {cheque, style})</code>", "<code>currency($amount, $cheque, $style)</code>", "<code>Currency(amount, cheque, Style)</code>"],
            ["Digits", "<code>to_bn_digits(s)</code> · <code>to_en_digits(s)</code>", "<code>toBnDigits(s)</code> · <code>toEnDigits(s)</code>", "<code>toBnDigits($s)</code> · <code>toEnDigits($s)</code>", "<code>ToBnDigits(s)</code> · <code>ToEnDigits(s)</code>"],
        ],
    )
    options = table(
        ["Option", "Values", "Default", "Effect"],
        [
            ["<code>style</code>", "<code>colloquial</code>, <code>formal</code>", "<code>colloquial</code>", f"hundred as {bn('শো')} ({bn('দুইশো')}) or {bn('শত')} ({bn('দুইশত')})"],
            ["<code>negative_style</code>", "<code>formal</code>, <code>colloquial</code>", "<code>formal</code>", f"minus sign as {bn('ঋণাত্মক')} or {bn('মাইনাস')}"],
            ["<code>short</code> (ordinal)", "boolean", "false", f"{bn('দ্বিতীয়')} → {bn('২য়')}, {bn('এগারোতম')} → {bn('১১তম')}"],
            ["<code>mode</code> (year)", "<code>auto</code>, <code>cardinal</code>", "<code>auto</code>", f"<code>auto</code> reads 1100–1999 in hundreds: {bn('উনিশশো একাত্তর')}"],
            ["<code>style</code> (date)", "<code>spoken</code>, <code>short</code>", "<code>spoken</code>", f"{bn('আঠাশে নভেম্বর')} or {bn('২৮শে নভেম্বর')}"],
            ["<code>cheque</code>", "boolean", "false", f"appends {bn('মাত্র')}"],
        ],
    )
    rows = [
        ("0", "words", "শূন্য"), ("101", "words", "একশো এক"), ("99999", "words", "নিরানব্বই হাজার নয়শো নিরানব্বই"),
        ("10000000", "words", "এক কোটি"), ("1000000000000", "words", "এক লাখ কোটি"), ('"-3.25"', "words", "ঋণাত্মক তিন দশমিক দুই পাঁচ"),
        ('"1.50"', "words", "এক দশমিক পাঁচ শূন্য"), ("200, formal", "words", "দুইশত"), ('"0.999"', "currency", "এক টাকা"),
        ('"0.75"', "currency", "পঁচাত্তর পয়সা"), ("1250, cheque", "currency", "এক হাজার দুইশো পঞ্চাশ টাকা মাত্র"),
        ("1 / 4 / 11", "ordinal", "প্রথম / চতুর্থ / এগারোতম"), ("2, short", "ordinal", "২য়"),
        ("1905 / 2000", "year", "উনিশশো পাঁচ / দুই হাজার"), ("(1, 1)", "date", "পহেলা জানুয়ারি"),
        ("(19, 7)", "date", "উনিশে জুলাই"), ("(16, 12, 1971)", "date", "ষোলোই ডিসেম্বর উনিশশো একাত্তর"),
        ("(1, 1, 2026), short", "date", "১লা জানুয়ারি ২০২৬"),
    ]
    examples = table(["Input", "Function", "Output"], [[f"<code>{html.escape(i)}</code>", f, bn(o)] for i, f, o in rows])
    errors = table(
        ["Error", "Raised when", "Python", "JS / TS", "PHP", "C#", "C++"],
        [
            ["InvalidInput", "malformed input, wrong type, fraction where an integer is needed, unknown option",
             "<code>InvalidInputError</code>", "<code>InvalidInputError</code>", "<code>InvalidInputException</code>", "<code>InvalidInputException</code>", "<code>invalid_input_error</code>"],
            ["OutOfRange", "valid but not allowed: <code>ordinal(0)</code>, <code>date(30, 2)</code>, negative money or years",
             "<code>OutOfRangeError</code>", "<code>OutOfRangeError</code>", "<code>OutOfRangeException</code>", "<code>OutOfRangeException</code>", "<code>out_of_range_error</code>"],
        ],
    )
    sections = [
        ("functions", "Functions", "<p>Every package exposes the same seven functions with idiomatic names. PHP uses positional or named arguments instead of an options object.</p>" + api),
        ("options", "Options", options),
        ("examples", "Examples", "<p>These come straight from the shared conformance vectors, so every package returns exactly this.</p>" + examples),
        ("numbers", "How numbers are read", f"""
<p>Numbers use the Indian system. The digit string is split from the right into a last group of three (hundreds), then groups of two (thousand, lakh), and everything above seven digits is read recursively before {bn('কোটি')}. Each two-digit chunk comes from the 0–99 table, because every one of those numbers has its own word.</p>
{code('''1,23,45,67,890  →  [123] কোটি  [45] লাখ  [67] হাজার  [8]শো  [90]
                →  একশো তেইশ কোটি পঁয়তাল্লিশ লাখ সাতষট্টি হাজার আটশো নব্বই''')}
<ul>
<li>The hundred word attaches with no space: {bn('দুইশো')}, not {bn('দুই শো')}.</li>
<li>{bn('শূন্য')} appears only for zero itself or as a fractional digit, never inside a number.</li>
<li>Decimals read each fractional digit, keeping trailing zeros exactly as given: <code>"1.50"</code> → {bn('এক দশমিক পাঁচ শূন্য')}.</li>
<li>Years from 1100 to 1999 are read in hundreds ({bn('উনিশশো একাত্তর')}); other years use the cardinal form ({bn('দুই হাজার ছাব্বিশ')}).</li>
<li>Dates use the traditional spoken forms {bn('পহেলা, দোসরা, তেসরা, চৌঠা')} for 1–4, then the number plus {bn('ই')} (5–18) or {bn('এ')} (19–31). Days are checked against the month, including leap years when a year is given.</li>
<li>Currency rounds paisa half-up to two places (<code>"1.005"</code> → {bn('এক টাকা এক পয়সা')}) and carries into taka when needed.</li>
</ul>"""),
        ("input", "Input rules", """
<ul>
<li>Integers in the language's native type, or strings. Strings are the exact path for decimals and very large numbers.</li>
<li>Strings may use ASCII or Bangla digits, or a mix; an optional leading <code>-</code>; <code>,</code> thousands separators in any grouping (<code>12,50,000</code> or <code>1,250,000</code>); and one <code>.</code> with digits after it. Surrounding whitespace is ignored.</li>
<li><code>.5</code>, <code>5.</code>, <code>+5</code>, <code>1e3</code> and <code>1,,000</code> are rejected.</li>
<li>Native floating-point values are rejected so an amount never silently becomes <code>0.30000000000000004</code>. Exact decimal types (Python <code>Decimal</code>, C# <code>decimal</code>) are accepted.</li>
</ul>"""),
        ("errors", "Errors", "<p>Every package raises two error types that share a base class (<code>BnSpellNumError</code>, <code>BnSpellNumException</code> or <code>bnspellnum::error</code>).</p>" + errors),
        ("spelling", "Spelling", f"""
<p>Bangla number spellings vary between dictionaries, textbooks and newspapers. bnspellnum uses the forms most common in Bangladeshi schoolbooks and print, and the spec records every choice: for example {bn('উনত্রিশ')} rather than {bn('ঊনত্রিশ')}, {bn('আঠাশ')} rather than {bn('আটাশ')}, and {bn('অষ্টআশি')} rather than {bn('আটাশি')}. See <a href="{REPO}/blob/main/spec/SPEC.md#10-spelling-decisions">SPEC § 10</a>.</p>
<div class="note"><p>Think a word is wrong? <a href="{REPO}/issues/new?template=spelling.yml">Open a spelling report</a> with a source. A fix is one line in <code>spec/data</code>, and it reaches all five languages at once.</p></div>"""),
        ("versioning", "Versioning", f"""
<p>The specification has its own version (currently <code>{SPEC_VERSION}</code>) and follows semantic versioning: any change to output bumps its major version. Each package is versioned separately and states which spec version it implements, so any two packages that implement the same spec version give the same output for the same input.</p>"""),
    ]
    doc_page("reference.html", "Reference", "Functions, options, input rules, errors and spelling decisions shared by every bnspellnum package.",
             "Behaviour shared by every package. The normative version is the <a href=\"" + REPO + "/blob/main/spec/SPEC.md\">specification</a>.", sections)


# --------------------------------------------------------------------------- #
# Language pages
# --------------------------------------------------------------------------- #
def lang_page(key: str, filename: str, title: str, lede: str, requirements: str, usage: str,
              api_rows: list[list[str]], types_html: str, errors_html: str, extra: list[tuple[str, str, str]] = ()) -> None:
    sections = [
        ("install", "Install", f"<p>{requirements}</p>" + code(INSTALL[key][1], "bash")),
        ("quick-start", "Quick start", code(usage, CODE_LANG[key])),
        ("api", "API", table(["Signature", "Returns"], api_rows)),
        ("input-types", "Input types", types_html),
        ("errors", "Errors", errors_html),
        *extra,
        ("more", "More", f"""<ul>
<li><a href="reference.html">Reference</a>: options, examples, input rules and spelling shared by every package.</li>
<li><a href="{REPO}/tree/main/packages/{key}">Source on GitHub</a>, and the <a href="{REPO}/blob/main/spec/SPEC.md">specification</a> it implements (spec {SPEC_VERSION}).</li>
</ul>"""),
    ]
    doc_page(filename, title, lede.replace("<code>", "").replace("</code>", ""), lede, sections)


def build_langs() -> None:
    lang_page(
        "python", "python.html", "Python",
        "<code>bnspellnum</code> on PyPI. Pure Python, zero dependencies, fully typed.",
        'Python 3.10 or newer. <a href="https://pypi.org/project/bnspellnum/">pypi.org/project/bnspellnum</a>',
        """import bnspellnum as bn
from decimal import Decimal

bn.words(1250000)                        # বারো লাখ পঞ্চাশ হাজার
bn.words(200, style="formal")            # দুইশত
bn.words("-3.25")                        # ঋণাত্মক তিন দশমিক দুই পাঁচ
bn.words(-7, negative_style="colloquial")  # মাইনাস সাত
bn.words(10**21)                         # এক কোটি কোটি কোটি
bn.currency(Decimal("1250.50"), cheque=True)
                                         # এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা মাত্র
bn.ordinal(2), bn.ordinal(2, short=True) # ('দ্বিতীয়', '২য়')
bn.year(1971)                            # উনিশশো একাত্তর
bn.date(16, 12, 1971)                    # ষোলোই ডিসেম্বর উনিশশো একাত্তর
bn.date(1, 1, year=2026, style="short")  # ১লা জানুয়ারি ২০২৬
bn.to_en_digits("১২,৫০,০০০")             # 12,50,000""",
        [
            ["<code>words(n, style=\"colloquial\", negative_style=\"formal\")</code>", "<code>str</code>"],
            ["<code>ordinal(n, short=False)</code>", "<code>str</code>"],
            ["<code>year(n, mode=\"auto\")</code>", "<code>str</code>"],
            ["<code>date(day, month, year=None, style=\"spoken\")</code>", "<code>str</code>"],
            ["<code>currency(amount, cheque=False, style=\"colloquial\")</code>", "<code>str</code>"],
            ["<code>to_bn_digits(s)</code>, <code>to_en_digits(s)</code>", "<code>str</code>"],
            ["<code>SPEC_VERSION</code>, <code>__version__</code>", "<code>str</code>"],
        ],
        "<p>Numbers accept <code>int</code> (any size), <code>str</code> and <code>decimal.Decimal</code>. <code>float</code> and <code>bool</code> raise <code>InvalidInputError</code>: pass <code>\"0.1\"</code> or <code>Decimal(\"0.1\")</code> instead. The digit helpers also accept an <code>int</code>.</p>",
        code("""try:
    bn.date(30, 2)
except bn.OutOfRangeError as e:          # also a bn.BnSpellNumError and a ValueError
    print(e)                             # day 30 is not valid for month 2""", "python"),
    )
    lang_page(
        "js", "javascript.html", "JavaScript / TypeScript",
        "<code>bnspellnum</code> on npm. ESM, CommonJS and a browser build, with TypeScript types. Zero dependencies.",
        'Node 18 or newer, or any modern browser. <a href="https://www.npmjs.com/package/bnspellnum">npmjs.com/package/bnspellnum</a>',
        """import { words, currency, ordinal, year, date, toBnDigits, toEnDigits } from "bnspellnum";
// or: const { words } = require("bnspellnum");

words(1250000);                          // বারো লাখ পঞ্চাশ হাজার
words(200, { style: "formal" });         // দুইশত
words("-3.25");                          // ঋণাত্মক তিন দশমিক দুই পাঁচ
words(-7, { negativeStyle: "colloquial" }); // মাইনাস সাত
words(10n ** 21n);                       // এক কোটি কোটি কোটি
currency("1250.50", { cheque: true });   // এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা মাত্র
ordinal(21, { short: true });            // ২১তম
year(1971);                              // উনিশশো একাত্তর
date(16, 12, { year: 1971 });            // ষোলোই ডিসেম্বর উনিশশো একাত্তর
date(28, 11, { style: "short" });        // ২৮শে নভেম্বর
toEnDigits("১২,৫০,০০০");                 // 12,50,000""",
        [
            ["<code>words(n, { style?, negativeStyle? })</code>", "<code>string</code>"],
            ["<code>ordinal(n, { short? })</code>", "<code>string</code>"],
            ["<code>year(n, { mode? })</code>", "<code>string</code>"],
            ["<code>date(day, month, { year?, style? })</code>", "<code>string</code>"],
            ["<code>currency(amount, { cheque?, style? })</code>", "<code>string</code>"],
            ["<code>toBnDigits(s)</code>, <code>toEnDigits(s)</code>", "<code>string</code>"],
            ["<code>SPEC_VERSION</code>, <code>VERSION</code>", "<code>string</code>"],
        ],
        "<p>Numbers accept a safe-integer <code>number</code>, a <code>bigint</code> or a <code>string</code>. A <code>number</code> that is not a safe integer (<code>1.5</code>, <code>2 ** 53</code>, <code>NaN</code>) throws <code>InvalidInputError</code>, so pass decimals and money as strings. Types for every option are exported (<code>WordsOptions</code>, <code>DateOptions</code> …).</p>"
        + "<h3>In the browser</h3>" + code(f"""<script src="https://cdn.jsdelivr.net/npm/bnspellnum@{JS_VERSION}/dist/index.global.js"></script>
<script>
  document.title = bnspellnum.words(2026);   // দুই হাজার ছাব্বিশ
</script>""", "html"),
        code("""import { date, OutOfRangeError, BnSpellNumError } from "bnspellnum";

try {
  date(30, 2);
} catch (e) {
  if (e instanceof OutOfRangeError) console.log(e.code, e.message); // "OutOfRange" ...
  // every error is also an instanceof BnSpellNumError
}""", "ts"),
    )
    lang_page(
        "php", "php.html", "PHP",
        "<code>ediphas/bnspellnum</code> on Packagist. Pure PHP string arithmetic: no bcmath or gmp needed.",
        'PHP 8.1 or newer. <a href="https://packagist.org/packages/ediphas/bnspellnum">packagist.org/packages/ediphas/bnspellnum</a>',
        """use Ediphas\\BnSpellNum\\BnSpellNum;

BnSpellNum::words(1250000);                    // বারো লাখ পঞ্চাশ হাজার
BnSpellNum::words(200, style: 'formal');       // দুইশত
BnSpellNum::words('-3.25');                    // ঋণাত্মক তিন দশমিক দুই পাঁচ
BnSpellNum::words('100000000000000000000000'); // একশো কোটি কোটি কোটি
BnSpellNum::currency('1250.50', cheque: true); // এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা মাত্র
BnSpellNum::ordinal(3, short: true);           // ৩য়
BnSpellNum::year(1971);                        // উনিশশো একাত্তর
BnSpellNum::date(16, 12, 1971);                // ষোলোই ডিসেম্বর উনিশশো একাত্তর
BnSpellNum::date(28, 11, style: 'short');      // ২৮শে নভেম্বর
BnSpellNum::toBnDigits('2026');                // ২০২৬""",
        [
            ["<code>words(int|string $n, string $style = 'colloquial', string $negativeStyle = 'formal')</code>", "<code>string</code>"],
            ["<code>ordinal(int|string $n, bool $short = false)</code>", "<code>string</code>"],
            ["<code>year(int|string $n, string $mode = 'auto')</code>", "<code>string</code>"],
            ["<code>date(int|string $day, int|string $month, int|string|null $year = null, string $style = 'spoken')</code>", "<code>string</code>"],
            ["<code>currency(int|string $amount, bool $cheque = false, string $style = 'colloquial')</code>", "<code>string</code>"],
            ["<code>toBnDigits(int|string $s)</code>, <code>toEnDigits(int|string $s)</code>", "<code>string</code>"],
            ["<code>BnSpellNum::VERSION</code>, <code>BnSpellNum::SPEC_VERSION</code>", "<code>string</code>"],
        ],
        "<p>All methods are static on <code>Ediphas\\BnSpellNum\\BnSpellNum</code>. Numbers accept <code>int</code> and numeric strings. Floats throw <code>InvalidInputException</code> whether or not <code>strict_types</code> is on, so pass decimals and money as strings.</p>",
        code("""use Ediphas\\BnSpellNum\\OutOfRangeException;

try {
    BnSpellNum::date(30, 2);
} catch (OutOfRangeException $e) {   // extends BnSpellNumException, an \\InvalidArgumentException
    echo $e->getMessage();
}""", "php"),
    )
    lang_page(
        "csharp", "csharp.html", "C# / .NET",
        "<code>BnSpellNum</code> on NuGet. .NET Standard 2.0 and .NET 8, zero dependencies.",
        'Any .NET implementation that supports .NET Standard 2.0 (.NET Framework 4.6.1+, .NET Core 2.0+, .NET 5+). <a href="https://www.nuget.org/packages/BnSpellNum">nuget.org/packages/BnSpellNum</a>',
        """using Ediphas.BnSpellNum;

BnSpell.Words(1250000);                        // বারো লাখ পঞ্চাশ হাজার
BnSpell.Words(200, Style.Formal);              // দুইশত
BnSpell.Words(1.50m);                          // এক দশমিক পাঁচ শূন্য
BnSpell.Words(BigInteger.Pow(10, 21));         // এক কোটি কোটি কোটি
BnSpell.Currency(1250.50m, cheque: true);      // এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা মাত্র
BnSpell.Ordinal(2, shortForm: true);           // ২য়
BnSpell.Year(1971);                            // উনিশশো একাত্তর
BnSpell.Date(16, 12, 1971);                    // ষোলোই ডিসেম্বর উনিশশো একাত্তর
BnSpell.Date(28, 11, style: DateStyle.Short);  // ২৮শে নভেম্বর
BnSpell.ToBnDigits("2026");                    // ২০২৬""",
        [
            ["<code>Words(long | BigInteger | decimal | string n, Style style = Colloquial, Style negativeStyle = Formal)</code>", "<code>string</code>"],
            ["<code>Ordinal(long | string n, bool shortForm = false)</code>", "<code>string</code>"],
            ["<code>Year(long | string n, YearMode mode = Auto)</code>", "<code>string</code>"],
            ["<code>Date(int day, int month, int? year = null, DateStyle style = Spoken)</code> (also <code>string</code> overload)", "<code>string</code>"],
            ["<code>Currency(decimal | long | string amount, bool cheque = false, Style style = Colloquial)</code>", "<code>string</code>"],
            ["<code>ToBnDigits(string | long)</code>, <code>ToEnDigits(string)</code>", "<code>string</code>"],
            ["<code>BnSpell.Version</code>, <code>BnSpell.SpecVersion</code>", "<code>string</code>"],
        ],
        "<p>The static class is <code>BnSpell</code> in namespace <code>Ediphas.BnSpellNum</code>, with enums <code>Style</code>, <code>YearMode</code> and <code>DateStyle</code>. The <code>decimal</code> overloads keep scale, so <code>1.50m</code> and <code>1.5m</code> read differently. There are no <code>double</code> overloads on purpose.</p>",
        code("""try
{
    BnSpell.Date(30, 2);
}
catch (OutOfRangeException e)   // derives from BnSpellNumException, an ArgumentException
{
    Console.WriteLine($"{e.Code}: {e.Message}");   // OutOfRange: ...
}""", "csharp"),
    )
    lang_page(
        "cpp", "cpp.html", "C++",
        "Header-only C++17. No dependencies, UTF-8 <code>std::string</code> output.",
        f'A C++17 compiler (GCC, Clang or MSVC). Download the release, or use CMake. <a href="{REPO}/releases">GitHub releases</a>',
        """#include <bnspellnum/bnspellnum.hpp>
namespace bn = bnspellnum;

bn::words(1250000);                            // বারো লাখ পঞ্চাশ হাজার
bn::words(200, bn::Style::formal);             // দুইশত
bn::words("18446744073709551616");             // any size via the string overload
bn::currency("1250.50", /*cheque=*/true);      // এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা মাত্র
bn::ordinal(2, /*short_form=*/true);           // ২য়
bn::year(1971);                                // উনিশশো একাত্তর
bn::date(16, 12, 1971);                        // ষোলোই ডিসেম্বর উনিশশো একাত্তর
bn::date(28, 11, std::nullopt, bn::DateStyle::short_form);  // ২৮শে নভেম্বর
bn::to_bn_digits("2026");                      // ২০২৬""",
        [
            ["<code>words(Int | std::string_view n, Style style = colloquial, Style negative_style = formal)</code>", "<code>std::string</code>"],
            ["<code>ordinal(Int | std::string_view n, bool short_form = false)</code>", "<code>std::string</code>"],
            ["<code>year(Int | std::string_view n, YearMode mode = automatic)</code>", "<code>std::string</code>"],
            ["<code>date(long long day, long long month, std::optional&lt;long long&gt; year = {}, DateStyle style = spoken)</code> (also <code>string_view</code> overload)", "<code>std::string</code>"],
            ["<code>currency(Int | std::string_view amount, bool cheque = false, Style style = colloquial)</code>", "<code>std::string</code>"],
            ["<code>to_bn_digits(Int | std::string_view)</code>, <code>to_en_digits(std::string_view)</code>", "<code>std::string</code>"],
            ["<code>bnspellnum::VERSION</code>, <code>bnspellnum::SPEC_VERSION</code>", "<code>const char*</code>"],
        ],
        "<p><code>Int</code> is any integral type except <code>bool</code> and character types. Strings are UTF-8 and may use Bangla digits. The headers are pure ASCII (Bangla text is stored as octal escapes), so the source encoding of your project doesn't matter. On Windows, set the console to UTF-8 (<code>chcp 65001</code>) before printing.</p>",
        code("""try {
    bn::date(30, 2);
} catch (const bn::out_of_range_error& e) {   // derives from bn::error, a std::invalid_argument
    std::cerr << e.what() << '\\n';
}""", "cpp"),
        extra=[("cmake", "CMake", code(f"""include(FetchContent)
FetchContent_Declare(bnspellnum
  GIT_REPOSITORY {REPO}.git
  GIT_TAG        cpp-v{CPP_VERSION}
  SOURCE_SUBDIR  packages/cpp)
FetchContent_MakeAvailable(bnspellnum)

target_link_libraries(your_app PRIVATE bnspellnum::bnspellnum)""", "cmake")
                + "<p>Or copy <code>include/bnspellnum/</code> from the release tarball into your include path. No build step is needed.</p>")],
    )


def main() -> None:
    bundle = ROOT / "packages/js/dist/index.global.js"
    if not bundle.exists():
        raise SystemExit("Build the JS package first: cd packages/js && npm ci && npm run build")
    shutil.copyfile(bundle, DOCS / "assets/bnspellnum.js")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    build_home()
    build_reference()
    build_langs()


if __name__ == "__main__":
    main()
