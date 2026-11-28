<div align="center">

# bnspellnum

**Spell out numbers in Bangla. One specification, five languages, identical output.**

বারো লাখ পঞ্চাশ হাজার · এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা · উনিশশো একাত্তর · আঠাশে নভেম্বর · ২০২৬

[![conformance](https://github.com/ediphasLabs/bnspellnum/actions/workflows/conformance.yml/badge.svg)](https://github.com/ediphasLabs/bnspellnum/actions/workflows/conformance.yml)
[![codegen](https://github.com/ediphasLabs/bnspellnum/actions/workflows/codegen-check.yml/badge.svg)](https://github.com/ediphasLabs/bnspellnum/actions/workflows/codegen-check.yml)
[![spec](https://img.shields.io/badge/spec-1.0.0-0b6e4f)](spec/SPEC.md)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
<br>
[![PyPI](https://img.shields.io/pypi/v/bnspellnum?label=PyPI)](https://pypi.org/project/bnspellnum/)
[![npm](https://img.shields.io/npm/v/bnspellnum?label=npm)](https://www.npmjs.com/package/bnspellnum)
[![Packagist](https://img.shields.io/packagist/v/ediphas/bnspellnum?label=Packagist)](https://packagist.org/packages/ediphas/bnspellnum)
[![NuGet](https://img.shields.io/nuget/v/BnSpellNum?label=NuGet)](https://www.nuget.org/packages/BnSpellNum)
[![C++ release](https://img.shields.io/github/v/release/ediphasLabs/bnspellnum?filter=cpp-*&label=C%2B%2B)](https://github.com/ediphasLabs/bnspellnum/releases)

**[Documentation & playground](https://ediphaslabs.github.io/bnspellnum/)** · [Install](#install) · [Quick start](#quick-start) · [Specification](spec/SPEC.md)

</div>

---

```python
bnspellnum.words(1250000)        # → "বারো লাখ পঞ্চাশ হাজার"
bnspellnum.currency("1250.50")   # → "এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা"
bnspellnum.year(1971)            # → "উনিশশো একাত্তর"
bnspellnum.date(28, 11)          # → "আঠাশে নভেম্বর"
bnspellnum.ordinal(21)           # → "একুশতম"
bnspellnum.to_bn_digits("2026")  # → "২০২৬"
```

## Why bnspellnum?

Bangla number words are irregular. Every number from 0 to 99 has its own word
(একাত্তর, নিরানব্বই, অষ্টআশি …), large numbers use the Indian system (হাজার, লাখ,
কোটি), and years, dates and amounts of money are each read differently. Most
projects end up with a hand-typed table in one language, a few typos, and
different output on the backend and the frontend.

bnspellnum fixes that:

- **Same output everywhere.** Python, JavaScript/TypeScript, PHP, C# and C++
  all pass the same [700+ shared test vectors](spec/vectors/), so an invoice
  rendered by your PHP backend matches the receipt your JS frontend shows.
- **One source of truth.** Every Bangla string lives in [`spec/data/`](spec/data/)
  and is generated into each package. Nobody types Bangla by hand in a port.
- **Zero runtime dependencies** and nothing to compile: `pip`, `npm`,
  `composer`, NuGet, or a single header for C++.
- **Any size.** The algorithm works on digit strings, so numbers like
  `"100000000000000000000000"` (একশো কোটি কোটি কোটি) work in every language
  without a big-integer library.
- **Real-world input.** Bangla digits (`"১২,৫০,০০০"`), comma separators in
  any grouping, surrounding whitespace, and exact decimals.
- **Money done right.** Taka and paisa with half-up rounding, cheque-style
  `মাত্র`, and no floating-point surprises.

## Install

**Python** (3.10+) · [PyPI](https://pypi.org/project/bnspellnum/) · [docs](https://ediphaslabs.github.io/bnspellnum/python.html)

```bash
pip install bnspellnum
```

**JavaScript / TypeScript** (Node 18+, browsers) · [npm](https://www.npmjs.com/package/bnspellnum) · [docs](https://ediphaslabs.github.io/bnspellnum/javascript.html)

```bash
npm install bnspellnum
```

```html
<script src="https://cdn.jsdelivr.net/npm/bnspellnum/dist/index.global.js"></script>
```

**PHP** (8.1+) · [Packagist](https://packagist.org/packages/ediphas/bnspellnum) · [docs](https://ediphaslabs.github.io/bnspellnum/php.html)

```bash
composer require ediphas/bnspellnum
```

**C# / .NET** (.NET Standard 2.0, .NET 8) · [NuGet](https://www.nuget.org/packages/BnSpellNum) · [docs](https://ediphaslabs.github.io/bnspellnum/csharp.html)

```bash
dotnet add package BnSpellNum
```

**C++** (C++17, header-only) · [Releases](https://github.com/ediphasLabs/bnspellnum/releases) · [docs](https://ediphaslabs.github.io/bnspellnum/cpp.html)

```bash
curl -L https://github.com/ediphasLabs/bnspellnum/releases/download/cpp-v0.1.0/bnspellnum-cpp-0.1.0.tar.gz | tar xz
# then add bnspellnum-cpp-0.1.0/include to your include path
```

or with CMake:

```cmake
include(FetchContent)
FetchContent_Declare(bnspellnum
  GIT_REPOSITORY https://github.com/ediphasLabs/bnspellnum.git
  GIT_TAG        cpp-v0.1.0
  SOURCE_SUBDIR  packages/cpp)
FetchContent_MakeAvailable(bnspellnum)
target_link_libraries(your_app PRIVATE bnspellnum::bnspellnum)
```

> Every package implements spec `1.0.0`, whose spelling choices
> ([SPEC § 10](spec/SPEC.md#10-spelling-decisions)) are signed off, so the same
> input gives the same output in every language.

## Quick start

### Python

```python
import bnspellnum as bn

bn.words(1250000)                        # 'বারো লাখ পঞ্চাশ হাজার'
bn.words(200, style="formal")            # 'দুইশত'
bn.words("-3.25")                        # 'ঋণাত্মক তিন দশমিক দুই পাঁচ'
bn.words(-7, negative_style="colloquial")  # 'মাইনাস সাত'
bn.currency("1250.50", cheque=True)      # 'এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা মাত্র'
bn.ordinal(2), bn.ordinal(2, short=True) # ('দ্বিতীয়', '২য়')
bn.year(1971), bn.year(2026)             # ('উনিশশো একাত্তর', 'দুই হাজার ছাব্বিশ')
bn.date(16, 12, 1971)                    # 'ষোলোই ডিসেম্বর উনিশশো একাত্তর'
bn.date(1, 1, 2026, style="short")       # '১লা জানুয়ারি ২০২৬'
bn.to_en_digits("১২,৫০,০০০")             # '12,50,000'
```

`int`, `str` and `decimal.Decimal` are accepted. `float` is rejected; use a
string or `Decimal` for fractional values so nothing is lost to binary rounding.

### JavaScript / TypeScript

```ts
import { words, currency, ordinal, year, date, toBnDigits } from "bnspellnum";

words(1250000);                          // "বারো লাখ পঞ্চাশ হাজার"
words(200, { style: "formal" });         // "দুইশত"
words(10n ** 21n);                       // "এক কোটি কোটি কোটি"
currency("1250.50", { cheque: true });   // "এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা মাত্র"
ordinal(21, { short: true });            // "২১তম"
year(1971);                              // "উনিশশো একাত্তর"
date(28, 11, { style: "short" });        // "২৮শে নভেম্বর"
toBnDigits("2026");                      // "২০২৬"
```

Ships as ESM, CommonJS and a browser IIFE (`window.bnspellnum`), with full
type definitions. Accepts safe-integer `number`s, `bigint` and strings.

### PHP

```php
use Ediphas\BnSpellNum\BnSpellNum;

BnSpellNum::words(1250000);              // "বারো লাখ পঞ্চাশ হাজার"
BnSpellNum::words('3.25');               // "তিন দশমিক দুই পাঁচ"
BnSpellNum::currency('1250.50', cheque: true);
BnSpellNum::ordinal(3, short: true);     // "৩য়"
BnSpellNum::year(1971);                  // "উনিশশো একাত্তর"
BnSpellNum::date(21, 2, style: 'spoken'); // "একুশে ফেব্রুয়ারি"
BnSpellNum::toBnDigits('2026');          // "২০২৬"
```

Pure PHP string arithmetic: no `bcmath` or `gmp` needed.

### C#

```csharp
using Ediphas.BnSpellNum;

BnSpell.Words(1250000);                  // "বারো লাখ পঞ্চাশ হাজার"
BnSpell.Words(200, Style.Formal);        // "দুইশত"
BnSpell.Currency(1250.50m, cheque: true);
BnSpell.Ordinal(1);                      // "প্রথম"
BnSpell.Year(1971);                      // "উনিশশো একাত্তর"
BnSpell.Date(16, 12, 1971);              // "ষোলোই ডিসেম্বর উনিশশো একাত্তর"
BnSpell.ToBnDigits("2026");              // "২০২৬"
```

Overloads for `long`, `BigInteger`, `decimal` (scale is preserved, so
`1.50m` reads `এক দশমিক পাঁচ শূন্য`) and `string`.

### C++

```cpp
#include <bnspellnum/bnspellnum.hpp>
namespace bn = bnspellnum;

bn::words(1250000);                      // "বারো লাখ পঞ্চাশ হাজার"
bn::words("18446744073709551616");       // any size via the string overload
bn::currency("1250.50", /*cheque=*/true);
bn::ordinal(11);                         // "এগারোতম"
bn::year(1971);                          // "উনিশশো একাত্তর"
bn::date(28, 11, std::nullopt, bn::DateStyle::short_form); // "২৮শে নভেম্বর"
bn::to_bn_digits("2026");                // "২০২৬"
```

All functions return UTF-8 `std::string`.

## API

Full per-language documentation, with a live playground, is at **[ediphaslabs.github.io/bnspellnum](https://ediphaslabs.github.io/bnspellnum/)**.


Every package exposes the same seven functions with idiomatic names.

| Function | Python / C++ | JS / TS / PHP | C# |
|---|---|---|---|
| Cardinal | `words(n, style, negative_style)` | `words(n, {style, negativeStyle})` | `Words(n, Style, Style)` |
| Ordinal | `ordinal(n, short)` | `ordinal(n, {short})` | `Ordinal(n, shortForm)` |
| Year | `year(n, mode)` | `year(n, {mode})` | `Year(n, YearMode)` |
| Date | `date(day, month, year, style)` | `date(day, month, {year, style})` | `Date(day, month, year, DateStyle)` |
| Currency | `currency(amount, cheque, style)` | `currency(amount, {cheque, style})` | `Currency(amount, cheque, Style)` |
| Digits | `to_bn_digits(s)`, `to_en_digits(s)` | `toBnDigits(s)`, `toEnDigits(s)` | `ToBnDigits(s)`, `ToEnDigits(s)` |

PHP uses positional or named arguments (`currency('5', cheque: true)`) instead of an options object.

### Options

| Option | Values | Default | Effect |
|---|---|---|---|
| `style` | `colloquial`, `formal` | `colloquial` | hundred as `শো` (দুইশো) or `শত` (দুইশত) |
| `negative_style` | `formal`, `colloquial` | `formal` | negative sign as `ঋণাত্মক` or `মাইনাস` |
| `short` (ordinal) | `true`, `false` | `false` | `দ্বিতীয়` → `২য়`, `এগারোতম` → `১১তম` |
| `mode` (year) | `auto`, `cardinal` | `auto` | `auto` reads 1100–1999 as hundreds: `উনিশশো একাত্তর` |
| `style` (date) | `spoken`, `short` | `spoken` | `আঠাশে নভেম্বর` or `২৮শে নভেম্বর` |
| `cheque` | `true`, `false` | `false` | appends `মাত্র` |

### What you get

| Input | Call | Output |
|---|---|---|
| `0` | `words` | শূন্য |
| `101` | `words` | একশো এক |
| `99999` | `words` | নিরানব্বই হাজার নয়শো নিরানব্বই |
| `10000000` | `words` | এক কোটি |
| `1000000000000` | `words` | এক লাখ কোটি |
| `"1.50"` | `words` | এক দশমিক পাঁচ শূন্য |
| `"0.999"` | `currency` | এক টাকা |
| `"0.75"` | `currency` | পঁচাত্তর পয়সা |
| `1` / `4` / `11` | `ordinal` | প্রথম / চতুর্থ / এগারোতম |
| `1905` / `2000` | `year` | উনিশশো পাঁচ / দুই হাজার |
| `(1, 1)` / `(4, 7)` / `(19, 7)` | `date` | পহেলা জানুয়ারি / চৌঠা জুলাই / উনিশে জুলাই |

### Input rules

- Integers in the language's native type, or strings. Strings are the exact path
  for decimals and very large numbers.
- Strings may use ASCII or Bangla digits (or both), an optional leading `-`,
  `,` thousands separators in any grouping (`12,50,000` or `1,250,000`) and one
  `.` with digits after it. Surrounding whitespace is ignored.
- Native floating-point values are rejected so a currency amount never silently
  becomes `0.30000000000000004`.

### Errors

Every package raises two error types with a shared base class:

| Error | Raised when | Python | JS / TS | PHP | C# | C++ |
|---|---|---|---|---|---|---|
| InvalidInput | malformed input or unknown option | `InvalidInputError` | `InvalidInputError` | `InvalidInputException` | `InvalidInputException` | `invalid_input_error` |
| OutOfRange | valid but not allowed (`ordinal(0)`, `date(30, 2)`, negative money) | `OutOfRangeError` | `OutOfRangeError` | `OutOfRangeException` | `OutOfRangeException` | `out_of_range_error` |

Base classes: `BnSpellNumError` (Python, JS; also a `ValueError` in Python),
`BnSpellNumException` (PHP, C#; both are `InvalidArgumentException` /
`ArgumentException`), `bnspellnum::error` (C++, a `std::invalid_argument`).

## How it works

```
spec/
├── SPEC.md           the algorithm and every rule, in pseudocode
├── data/*.json       every Bangla word: the single source of truth
└── vectors/*.json    700+ conformance cases: input → expected output or error
codegen/generate.py   spec/data → a table file in each package
packages/
├── python/  js/  php/  csharp/  cpp/    thin native ports (~250 lines each)
docs/                 documentation website (GitHub Pages), built by docs/build.py
```

Each port is a short, structurally parallel translation of
[`SPEC.md`](spec/SPEC.md). Its word tables are generated from `spec/data`, and
its test suite reads `spec/vectors` directly. CI runs every port against every
vector on each push, and fails if a generated file is stale or was edited by
hand.

The core idea fits in a few lines. Split the digit string into crore groups
from the right, recurse on everything above the last seven digits, and look the
remaining two-digit chunks up in the 0–99 table:

```
1,23,45,67,890  →  [123] কোটি  [45] লাখ  [67] হাজার  [8]শো  [90]
                →  একশো তেইশ কোটি পঁয়তাল্লিশ লাখ সাতষট্টি হাজার আটশো নব্বই
```

## Spelling

Bangla number spellings vary between dictionaries, textbooks and newspapers.
bnspellnum uses the forms most common in Bangladeshi schoolbooks and print, and
documents every choice in [SPEC § 10](spec/SPEC.md#10-spelling-decisions)
(for example উনত্রিশ rather than ঊনত্রিশ, and আঠাশ rather than আটাশ).

If you think a spelling is wrong, please
[open a spelling report](https://github.com/ediphasLabs/bnspellnum/issues/new?template=spelling.yml)
with a source. A fix is a one-line change in `spec/data`, and it reaches all
five languages at once.

## Contributing

Contributions are welcome: new test vectors, spelling reports, bug fixes, and
ports to new languages. See [CONTRIBUTING.md](CONTRIBUTING.md). The short
version is:

1. Behaviour changes start in `spec/SPEC.md` and `spec/vectors/`, never in a port.
2. Bangla text changes go in `spec/data/`, followed by `python codegen/generate.py`.
3. Every port must pass 100% of the vectors.

## Roadmap

- [x] Cardinals, decimals, negatives, ordinals, years, dates, currency, digit conversion
- [x] Python, JavaScript/TypeScript, PHP, C#, C++
- [x] Spelling sign-off and spec 1.0.0
- [x] First releases on PyPI, npm, Packagist, NuGet and GitHub (C++)
- [ ] `parse("এক হাজার দুইশো") → 1200` (v2)

## License

[MIT](LICENSE) © Ediphas Labs
