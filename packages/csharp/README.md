# BnSpellNum for .NET

Spell out numbers in Bangla: words, taka/paisa, ordinals, years and dates.
Zero dependencies, .NET Standard 2.0 and .NET 8. Implements the
[bnspellnum spec](https://github.com/ediphasLabs/bnspellnum/blob/main/spec/SPEC.md) `1.0.0`,
and gives the same output as the Python, JavaScript, PHP and C++ packages.

```bash
dotnet add package BnSpellNum
```

```csharp
using Ediphas.BnSpellNum;

BnSpell.Words(1250000);                    // "বারো লাখ পঞ্চাশ হাজার"
BnSpell.Words(200, Style.Formal);          // "দুইশত"
BnSpell.Words(1.50m);                      // "এক দশমিক পাঁচ শূন্য" (decimal scale is kept)
BnSpell.Currency(1250.50m, cheque: true);  // "এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা মাত্র"
BnSpell.Ordinal(2, shortForm: true);       // "২য়"
BnSpell.Year(1971);                        // "উনিশশো একাত্তর"
BnSpell.Date(16, 12, 1971);                // "ষোলোই ডিসেম্বর উনিশশো একাত্তর"
BnSpell.Date(28, 11, style: DateStyle.Short); // "২৮শে নভেম্বর"
BnSpell.ToBnDigits("2026");                // "২০২৬"
```

- Overloads for `long`, `System.Numerics.BigInteger`, `decimal` and `string`
  (ASCII or Bangla digits, `,` separators, one `.`).
- Errors: `InvalidInputException` and `OutOfRangeException`, both deriving from
  `BnSpellNumException` (an `ArgumentException`), with a `Code` property.

Full documentation, with a live playground: **[ediphaslabs.github.io/bnspellnum](https://ediphaslabs.github.io/bnspellnum/csharp.html)**. MIT © Ediphas Labs.
