# bnspellnum for C++

Spell out numbers in Bangla: words, taka/paisa, ordinals, years and dates.
Header-only C++17, no dependencies, returns UTF-8 `std::string`. Implements the
[bnspellnum spec](https://github.com/ediphasLabs/bnspellnum/blob/main/spec/SPEC.md) `1.0.0`,
and gives the same output as the Python, JavaScript, PHP and C# packages.

## Use it

Copy `include/bnspellnum/` into your include path, or with CMake:

```cmake
include(FetchContent)
FetchContent_Declare(bnspellnum
  GIT_REPOSITORY https://github.com/ediphasLabs/bnspellnum.git
  GIT_TAG main
  SOURCE_SUBDIR packages/cpp)
FetchContent_MakeAvailable(bnspellnum)
target_link_libraries(your_app PRIVATE bnspellnum::bnspellnum)
```

```cpp
#include <bnspellnum/bnspellnum.hpp>
namespace bn = bnspellnum;

bn::words(1250000);                          // "বারো লাখ পঞ্চাশ হাজার"
bn::words(200, bn::Style::formal);           // "দুইশত"
bn::words("18446744073709551616");           // any size via the string overload
bn::currency("1250.50", /*cheque=*/true);    // "এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা মাত্র"
bn::ordinal(2, /*short_form=*/true);         // "২য়"
bn::year(1971);                              // "উনিশশো একাত্তর"
bn::date(16, 12, 1971);                      // "ষোলোই ডিসেম্বর উনিশশো একাত্তর"
bn::date(28, 11, std::nullopt, bn::DateStyle::short_form); // "২৮শে নভেম্বর"
bn::to_bn_digits("2026");                    // "২০২৬"
```

- Overloads for every integral type and for `std::string_view` (ASCII or
  Bangla UTF-8 digits, `,` separators, one `.`).
- Errors: `bn::invalid_input_error` and `bn::out_of_range_error`, both deriving
  from `bn::error` (a `std::invalid_argument`).
- The headers are pure ASCII (Bangla strings are octal escapes), so the
  source encoding doesn't matter. On MSVC, set the console to UTF-8 to print output.

## Test

```bash
cmake -S . -B build && cmake --build build && ctest --test-dir build --output-on-failure
```

Full documentation, with a live playground: **[ediphaslabs.github.io/bnspellnum](https://ediphaslabs.github.io/bnspellnum/cpp.html)**. MIT © Ediphas Labs.
