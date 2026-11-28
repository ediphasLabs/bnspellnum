# bnspellnum for PHP

Spell out numbers in Bangla: words, taka/paisa, ordinals, years and dates.
Zero dependencies (no bcmath or gmp), PHP ≥ 8.1. Implements the
[bnspellnum spec](https://github.com/ediphasLabs/bnspellnum/blob/main/spec/SPEC.md) `1.0.0`,
and gives the same output as the Python, JavaScript, C# and C++ packages.

> This directory is mirrored to [ediphasLabs/bnspellnum-php](https://github.com/ediphasLabs/bnspellnum-php)
> for Packagist. Please open issues and pull requests on the
> [main repository](https://github.com/ediphasLabs/bnspellnum).

```bash
composer require ediphas/bnspellnum
```

```php
use Ediphas\BnSpellNum\BnSpellNum;

BnSpellNum::words(1250000);                    // "বারো লাখ পঞ্চাশ হাজার"
BnSpellNum::words(200, style: 'formal');       // "দুইশত"
BnSpellNum::words('-3.25');                    // "ঋণাত্মক তিন দশমিক দুই পাঁচ"
BnSpellNum::currency('1250.50', cheque: true); // "এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা মাত্র"
BnSpellNum::ordinal(3, short: true);           // "৩য়"
BnSpellNum::year(1971);                        // "উনিশশো একাত্তর"
BnSpellNum::date(16, 12, 1971);                // "ষোলোই ডিসেম্বর উনিশশো একাত্তর"
BnSpellNum::date(28, 11, style: 'short');      // "২৮শে নভেম্বর"
BnSpellNum::toBnDigits('2026');                // "২০২৬"
```

- Accepts `int` and numeric strings (ASCII or Bangla digits, `,` separators,
  one `.`). Floats throw `InvalidInputException`; pass a string instead.
- Errors: `InvalidInputException` and `OutOfRangeException`, both extending
  `BnSpellNumException` (an `\InvalidArgumentException`).

Full documentation, with a live playground: **[ediphaslabs.github.io/bnspellnum](https://ediphaslabs.github.io/bnspellnum/php.html)**. MIT © Ediphas Labs.
