# bnspellnum for JavaScript / TypeScript

Spell out numbers in Bangla: words, taka/paisa, ordinals, years and dates.
Zero dependencies, ESM + CommonJS + browser build, TypeScript types included.
Implements the [bnspellnum spec](https://github.com/ediphasLabs/bnspellnum/blob/main/spec/SPEC.md) `1.0.0`,
and gives the same output as the Python, PHP, C# and C++ packages.

```bash
npm install bnspellnum
```

```ts
import { words, currency, ordinal, year, date, toBnDigits, toEnDigits } from "bnspellnum";

words(1250000);                        // "বারো লাখ পঞ্চাশ হাজার"
words(200, { style: "formal" });       // "দুইশত"
words("-3.25");                        // "ঋণাত্মক তিন দশমিক দুই পাঁচ"
words(10n ** 21n);                     // "এক কোটি কোটি কোটি"
currency("1250.50", { cheque: true }); // "এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা মাত্র"
ordinal(21, { short: true });          // "২১তম"
year(1971);                            // "উনিশশো একাত্তর"
date(16, 12, { year: 1971 });          // "ষোলোই ডিসেম্বর উনিশশো একাত্তর"
toBnDigits("2026");                    // "২০২৬"
toEnDigits("১২,৫০,০০০");               // "12,50,000"
```

In the browser without a bundler:

```html
<script src="https://cdn.jsdelivr.net/npm/bnspellnum@0.1.1/dist/index.global.js"></script>
<script>console.log(bnspellnum.words(2026));</script>
```

- Accepts safe-integer `number`s, `bigint` and strings (ASCII or Bangla digits,
  `,` separators, one `.`). Non-integer numbers throw `InvalidInputError`;
  pass a string so nothing is lost to floating point.
- Errors: `InvalidInputError` and `OutOfRangeError`, both extending
  `BnSpellNumError` with a `code` property.

Full documentation, with a live playground: **[ediphaslabs.github.io/bnspellnum](https://ediphaslabs.github.io/bnspellnum/javascript.html)**. MIT © Ediphas Labs.
