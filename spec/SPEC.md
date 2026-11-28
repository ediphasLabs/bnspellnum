# bnspellnum specification

**Spec version:** see [`VERSION`](VERSION) (currently `1.0.0`).

This document is the single normative description of how bnspellnum turns
numbers into Bangla words. Every language package is a port of this document.
A port is conforming when it passes every case in [`vectors/`](vectors/).

- Word tables live in [`data/`](data/) and are the only source of Bangla text.
  Ports never type Bangla strings by hand; `codegen/generate.py` writes them.
- All text is UTF-8 and Unicode **NFC**. In NFC, `য়` is the two code points
  `U+09AF U+09BC` (the precomposed `U+09DF` is a composition exclusion).
  Ports must emit exactly the bytes in the data files.
- The spec follows semantic versioning: any change to output is a breaking
  change and bumps the major version.

---

## 1. Definitions

| Symbol | Meaning | Source |
|---|---|---|
| `T[i]` | word for `0 ≤ i ≤ 99` | `numbers_0_99.json` → `colloquial` (with `formal` overrides when `style = formal`) |
| `HUNDRED` | `শো` (colloquial) or `শত` (formal), attached with no space | `units.json` |
| `THOUSAND`, `LAKH`, `CRORE` | `হাজার`, `লাখ`, `কোটি` | `units.json` |
| `POINT` | `দশমিক` | `units.json` |
| `NEG` | `ঋণাত্মক` (formal) or `মাইনাস` (colloquial) | `units.json` |

Words are joined with a single ASCII space (`U+0020`). Output never has
leading, trailing or doubled spaces.

---

## 2. Input normalization

Every numeric argument goes through `parse_number`. It returns
`(negative, int_digits, frac_digits)`.

1. **Native integers** (Python `int`, JS `number`/`bigint`, PHP `int`,
   C# integral types / `BigInteger`, C++ integral types) are converted to their
   decimal string. In JS a `number` must satisfy `Number.isSafeInteger`.
2. **Exact decimals** (Python `Decimal`, C# `decimal`) are converted to a
   plain (non-exponent) decimal string, preserving their scale.
3. **Native floating point** values (Python `float`, PHP `float`, a JS
   `number` that is not a safe integer) are rejected with `InvalidInput`.
   Use a string for fractional values. Booleans are rejected with `InvalidInput`.
4. **Strings**:
   1. Strip leading/trailing ASCII whitespace (`space \t \n \r \f \v`).
   2. Convert Bangla digits `০–৯` to ASCII `0–9`. Mixing is allowed.
   3. The result must match `^-?[0-9]+(,[0-9]+)*(\.[0-9]+)?$`, otherwise
      `InvalidInput`. Commas are thousands separators in any grouping
      (`12,50,000` and `1,250,000` are both fine) and are removed.
      `.5`, `5.`, `+5`, `1e3`, `1,,0` and `""` are invalid.
5. `int_digits` has its leading zeros removed (`"0"` if nothing remains).
   `frac_digits` is kept **exactly** as written, trailing zeros included, or
   is absent when there is no `.`.
6. If the value is zero (`int_digits = "0"` and `frac_digits` is absent or all
   zeros) then `negative` is forced to `false`, so `-0` reads as `শূন্য`.

`parse_integer` is `parse_number` plus: `frac_digits` must be absent,
otherwise `InvalidInput` (`"5.0"` is not an integer).

Option values that are not one of the documented strings raise `InvalidInput`
(dynamic languages only; typed languages use enums).

---

## 3. Errors

| Error | When |
|---|---|
| `InvalidInput` | the value is malformed: wrong type, bad string, fraction where an integer is needed, unknown option |
| `OutOfRange` | the value is well-formed but not allowed: ordinal `< 1`, negative year, negative currency, month not in 1–12, day not valid for the month |

Each port exposes both as distinct exception types sharing a common base.

---

## 4. Cardinal — `words(n, style = colloquial, negative_style = formal)`

```
cardinal(d):                       # d: digit string, no leading zeros
  if len(d) <= 2: return T[int(d)]
  parts = []
  if len(d) > 7:
      parts += [cardinal(d[:-7]), CRORE]      # recursive: এক লাখ কোটি works
      d = d[-7:]
  r = int(d)                                   # now r < 10^7
  if r >= 100000: parts += [T[r / 100000], LAKH];     r %= 100000
  if r >= 1000:   parts += [T[r / 1000],   THOUSAND]; r %= 1000
  if r >= 100:    parts += [T[r / 100] + HUNDRED];    r %= 100
  if r > 0:       parts += [T[r]]
  return join(parts, " ")
```

The algorithm works on the **digit string**, so every port supports
arbitrarily large integers without a big-integer library: only the last seven
digits are ever converted to a machine integer.

`words(n)`:

```
(neg, i, f) = parse_number(n)
out = cardinal(i)
if f present: out += " " + POINT + " " + join(T[digit] for digit in f, " ")
if neg:       out = NEG[negative_style] + " " + out
```

- `শূন্য` appears only when the integer part is zero, or as a fractional digit.
- `100` → `একশো` (formal `একশত`); `101` → `একশো এক`; `1000000000` → `একশো কোটি`.
- `3.25` → `তিন দশমিক দুই পাঁচ`; `"1.50"` → `এক দশমিক পাঁচ শূন্য`.

---

## 5. Ordinal — `ordinal(n, short = false)`

`n = parse_integer(n)`; `n < 1` → `OutOfRange`.

| n | `short = false` | `short = true` |
|---|---|---|
| 1–10 | `ordinals.words[n-1]` (প্রথম … দশম) | `ordinals.short[n-1]` (১ম … ১০ম) |
| ≥ 11 | `cardinal(n) + "তম"` (এগারোতম, একশোতম) | `bn_digits(n) + "তম"` (১১তম) |

The suffix attaches with no space. Ordinals always use the colloquial table.

---

## 6. Year — `year(n, mode = auto)`

`n = parse_integer(n)`; negative → `OutOfRange`.

- `mode = auto` and `1100 ≤ n ≤ 1999`: `T[n / 100] + HUNDRED`, followed by
  `" " + T[n % 100]` when `n % 100 > 0`.
  `1971` → `উনিশশো একাত্তর`, `1905` → `উনিশশো পাঁচ`, `1900` → `উনিশশো`.
- Otherwise (and always for `mode = cardinal`): `cardinal(n)`.
  `2026` → `দুই হাজার ছাব্বিশ`, `1000` → `এক হাজার`.

Years always use the colloquial `শো`.

---

## 7. Date — `date(day, month, year = none, style = spoken)`

`day`, `month` and `year` go through `parse_integer`.

1. `month` must be 1–12, else `OutOfRange`.
2. `year`, if given, must be ≥ 1, else `OutOfRange`.
3. `day` must be between 1 and `month_days[month-1]`, else `OutOfRange`.
   February has 29 days when no year is given. With a year, February 29 needs a
   Gregorian leap year (`y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)`; ports
   may compute this from the last four digits since 400 divides 10000).
4. The day:
   - `spoken`: `spoken_days[day]` for 1–4 (পহেলা, দোসরা, তেসরা, চৌঠা),
     otherwise `T[day] + spoken_suffix(day)` (পাঁচই, আঠারোই, উনিশে, আঠাশে).
   - `short`: `bn_digits(day) + short_suffix(day)` (১লা, ২রা, ৪ঠা, ৫ই, ২৮শে).
   - Both suffixes come from `date.json → suffix_rules`. They differ for days
     19–31: every number word from উনিশ to একত্রিশ already ends in `শ`, so the
     spoken suffix is only the vowel sign `ে` (আঠাশ → আঠাশে), while the short
     suffix is `শে` (২৮শে).
5. Output: `<day> <months[month-1]>`, then `" " + year_part` when a year is
   given: `year(y)` (auto mode) for `spoken`, `bn_digits(y)` for `short`.

`date(28, 11)` → `আঠাশে নভেম্বর`; `date(16, 12, 1971)` → `ষোলোই ডিসেম্বর উনিশশো একাত্তর`;
`date(1, 1, 2026, short)` → `১লা জানুয়ারি ২০২৬`.

---

## 8. Currency — `currency(amount, cheque = false, style = colloquial)`

1. `(neg, taka, f) = parse_number(amount)`; `neg` → `OutOfRange`.
2. Paisa is `f` rounded **half-up** to two places:
   - pad `f` on the right with zeros to at least 2 digits (absent → `"00"`);
   - `paisa = int(f[0:2])`; if `f` has a third digit and it is `≥ 5`, `paisa += 1`;
   - if `paisa == 100`, then `paisa = 0` and `taka = taka + 1` (string increment).
3. Output:
   - `taka > 0` or `paisa == 0`: `cardinal(taka) + " টাকা"`, then
     `" " + T[paisa] + " পয়সা"` when `paisa > 0`;
   - `taka == 0` and `paisa > 0`: `T[paisa] + " পয়সা"` only.
4. `cheque = true` appends `" মাত্র"`.

`style` selects the hundred word as in `words`.
`"1250.50"` → `এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা`;
`"0.999"` → `এক টাকা`; `"0"` → `শূন্য টাকা`.

---

## 9. Digits — `to_bn_digits(s)`, `to_en_digits(s)`

Map `0–9` ↔ `০–৯` one-to-one. Every other character, including `.`, `,`,
`-` and other scripts, is copied unchanged. Dynamic languages also accept an
integer and convert it to its decimal string first.

---

## 10. Spelling decisions

The 0–99 table follows the spellings in common use in Bangladeshi primary
school mathematics books and print media. Where usage varies, these choices
were made:

| Number | Chosen | Alternatives seen | Note |
|---|---|---|---|
| 6, 9 | ছয়, নয় | ছয়, নয় (precomposed `U+09DF`) | Same letters; NFC uses `য + ় `. |
| 14 | চৌদ্দ | চোদ্দ, চোদ্দো | |
| 19, 29, 39 … 89 | উনিশ, উনত্রিশ, উনচল্লিশ, উনপঞ্চাশ, উনষাট, উনসত্তর, উনআশি, উননব্বই | ঊনিশ, ঊনত্রিশ … (with ঊ) | See § 11, decision 1. |
| 20 | বিশ | কুড়ি | কুড়ি is colloquial counting, not used for composed numbers. |
| 28 | আঠাশ | আটাশ | |
| 30 | ত্রিশ | তিরিশ | |
| 88 | অষ্টআশি | আটাশি | |
| 100 | একশো / একশত | একশ, শ | `শো` colloquial default, `শত` formal. |
| 1–4 (date) | পহেলা, দোসরা, তেসরা, চৌঠা | | Traditional spoken day names. |
| Months | জানুয়ারি … ডিসেম্বর | জানুয়ারী, ফেব্রুয়ারী | Bangla Academy spelling with short ই. |

Other decisions:

- Negative uses `ঋণাত্মক` by default in **both** styles; `মাইনাস` is opt-in via
  `negative_style = colloquial`.
- Days that do not exist (February 30, April 31) raise `OutOfRange`, the same as
  day 32, because the input is well-formed but outside the valid range.
- Negative currency raises `OutOfRange` rather than printing a sign.

## 11. Resolved questions

These were reviewed and signed off by the maintainers on 2026-11-28, when the
spec was frozen at 1.0.0. Changing any of them changes output, so it needs a
new major spec version.

1. **ঊন vs উন.** Bangla Academy's dictionary prefers the tatsama prefix ঊন‑
   (ঊনত্রিশ, ঊনচল্লিশ …), while much everyday print uses উন‑.
   **Decision:** উন‑ throughout, consistent with উনিশ.
2. **28 and 88.** **Decision:** আঠাশ (not আটাশ) and অষ্টআশি (not আটাশি).
3. **Formal 0–99 table.** **Decision:** identical to the colloquial table
   (`formal: null`). The `formal` style changes only the hundred word (শত).

New spelling questions go to the issue tracker as spelling reports.
