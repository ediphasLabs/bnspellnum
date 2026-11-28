// bnspellnum — spell out numbers in Bangla. Header-only, C++17, no dependencies.
// https://github.com/ediphasLabs/bnspellnum  (MIT License)
//
// A direct port of spec/SPEC.md; keep it structurally parallel with the other ports.
// All functions return UTF-8 encoded std::string. Arithmetic is done on digit
// strings, so integers of any size work through the std::string_view overloads.
#ifndef BNSPELLNUM_HPP
#define BNSPELLNUM_HPP

#include <cstddef>
#include <optional>
#include <stdexcept>
#include <string>
#include <string_view>
#include <type_traits>
#include <vector>

#include "tables.hpp"

namespace bnspellnum {

inline constexpr const char* VERSION = "0.1.0";
inline constexpr const char* SPEC_VERSION = tables::SPEC_VERSION;

/// colloquial: দুইশো / মাইনাস.  formal: দুইশত / ঋণাত্মক.
enum class Style { colloquial, formal };
/// automatic: 1971 → উনিশশো একাত্তর.  cardinal: always words().
enum class YearMode { automatic, cardinal };
/// spoken: আঠাশে নভেম্বর.  short_form: ২৮শে নভেম্বর.
enum class DateStyle { spoken, short_form };

/// Base class for every exception thrown by bnspellnum.
class error : public std::invalid_argument {
 public:
  using std::invalid_argument::invalid_argument;
};
/// The input is malformed (bad string, fraction where an integer is needed...).
class invalid_input_error : public error {
 public:
  using error::error;
};
/// The input is well-formed but outside the allowed range.
class out_of_range_error : public error {
 public:
  using error::error;
};

namespace detail {

struct parsed {
  bool negative = false;
  std::string digits;               // no leading zeros, "0" for zero
  std::optional<std::string> frac;  // exactly as written
};

inline bool is_ws(char c) { return c == ' ' || c == '\t' || c == '\n' || c == '\r' || c == '\f' || c == '\v'; }
inline bool is_digit(char c) { return c >= '0' && c <= '9'; }

// Bangla digits ০-৯ are U+09E6..U+09EF = E0 A7 A6 .. E0 A7 AF in UTF-8.
inline std::string bn_to_en(std::string_view s) {
  std::string out;
  out.reserve(s.size());
  for (std::size_t i = 0; i < s.size(); ++i) {
    auto b0 = static_cast<unsigned char>(s[i]);
    if (b0 == 0xE0 && i + 2 < s.size() && static_cast<unsigned char>(s[i + 1]) == 0xA7) {
      auto b2 = static_cast<unsigned char>(s[i + 2]);
      if (b2 >= 0xA6 && b2 <= 0xAF) {
        out.push_back(static_cast<char>('0' + (b2 - 0xA6)));
        i += 2;
        continue;
      }
    }
    out.push_back(s[i]);
  }
  return out;
}

inline std::string en_to_bn(std::string_view s) {
  std::string out;
  out.reserve(s.size() * 3);
  for (char c : s) {
    if (is_digit(c)) out += tables::BN_DIGITS[c - '0'];
    else out.push_back(c);
  }
  return out;
}

// ^-?[0-9]+(,[0-9]+)*(\.[0-9]+)?$
inline bool valid_number(const std::string& s) {
  std::size_t i = 0, n = s.size();
  if (i < n && s[i] == '-') ++i;
  auto run = [&]() {
    std::size_t start = i;
    while (i < n && is_digit(s[i])) ++i;
    return i > start;
  };
  if (!run()) return false;
  while (i < n && s[i] == ',') {
    ++i;
    if (!run()) return false;
  }
  if (i < n && s[i] == '.') {
    ++i;
    if (!run()) return false;
  }
  return i == n;
}

inline parsed parse_number(std::string_view value) {
  std::size_t b = 0, e = value.size();
  while (b < e && is_ws(value[b])) ++b;
  while (e > b && is_ws(value[e - 1])) --e;
  std::string s = bn_to_en(value.substr(b, e - b));
  if (!valid_number(s)) throw invalid_input_error("not a valid number: \"" + std::string(value) + "\"");
  parsed p;
  std::size_t i = 0;
  if (s[0] == '-') {
    p.negative = true;
    i = 1;
  }
  std::string int_part;
  for (; i < s.size() && s[i] != '.'; ++i)
    if (s[i] != ',') int_part.push_back(s[i]);
  if (i < s.size()) p.frac = s.substr(i + 1);
  std::size_t nz = int_part.find_first_not_of('0');
  p.digits = nz == std::string::npos ? "0" : int_part.substr(nz);
  if (p.digits == "0" && (!p.frac || p.frac->find_first_not_of('0') == std::string::npos)) p.negative = false;
  return p;
}

inline parsed parse_integer(std::string_view value) {
  parsed p = parse_number(value);
  if (p.frac) throw invalid_input_error("expected an integer: \"" + std::string(value) + "\"");
  return p;
}

inline long small_int(const std::string& digits) { return digits.size() <= 9 ? std::stol(digits) : 1000000000L; }

inline const char* const* table_for(Style style) {
  return style == Style::formal ? tables::NUMBERS_FORMAL : tables::NUMBERS;
}
inline const char* hundred_for(Style style) {
  return style == Style::formal ? tables::HUNDRED_FORMAL : tables::HUNDRED_COLLOQUIAL;
}

inline std::string join(const std::vector<std::string>& parts) {
  std::string out;
  for (std::size_t i = 0; i < parts.size(); ++i) {
    if (i) out.push_back(' ');
    out += parts[i];
  }
  return out;
}

inline std::string cardinal(std::string d, const char* const* table, const char* hundred) {
  if (d.size() <= 2) return table[std::stoi(d)];
  std::vector<std::string> parts;
  if (d.size() > 7) {
    parts.push_back(cardinal(d.substr(0, d.size() - 7), table, hundred));
    parts.emplace_back(tables::CRORE);
    d = d.substr(d.size() - 7);
  }
  long r = std::stol(d);
  if (r >= 100000) {
    parts.emplace_back(table[r / 100000]);
    parts.emplace_back(tables::LAKH);
    r %= 100000;
  }
  if (r >= 1000) {
    parts.emplace_back(table[r / 1000]);
    parts.emplace_back(tables::THOUSAND);
    r %= 1000;
  }
  if (r >= 100) {
    parts.push_back(std::string(table[r / 100]) + hundred);
    r %= 100;
  }
  if (r > 0) parts.emplace_back(table[r]);
  return join(parts);
}

inline std::string increment(std::string d) {
  for (std::size_t i = d.size(); i-- > 0;) {
    if (d[i] == '9') {
      d[i] = '0';
    } else {
      ++d[i];
      return d;
    }
  }
  return "1" + d;
}

inline std::string year_words(const std::string& digits, YearMode mode) {
  if (mode == YearMode::automatic && digits.size() == 4 && digits[0] == '1' && digits[1] != '0') {
    int hi = std::stoi(digits.substr(0, 2));
    int lo = std::stoi(digits.substr(2));
    std::string out = std::string(tables::NUMBERS[hi]) + tables::HUNDRED_COLLOQUIAL;
    return lo > 0 ? out + " " + tables::NUMBERS[lo] : out;
  }
  return cardinal(digits, tables::NUMBERS, tables::HUNDRED_COLLOQUIAL);
}

template <class T>
inline constexpr bool is_int_v = std::is_integral_v<T> && !std::is_same_v<T, bool> &&
                                 !std::is_same_v<T, char> && !std::is_same_v<T, wchar_t> &&
                                 !std::is_same_v<T, char16_t> && !std::is_same_v<T, char32_t>;

template <class T>
using if_int = std::enable_if_t<is_int_v<T>, int>;

}  // namespace detail

// ------------------------------------------------------------------------- //
// Public API
// ------------------------------------------------------------------------- //

/// Spell a number in Bangla words. Accepts ASCII or Bangla digits, an optional
/// leading '-', ',' separators and a '.' fraction: words("1250000") → "বারো লাখ পঞ্চাশ হাজার".
inline std::string words(std::string_view n, Style style = Style::colloquial,
                         Style negative_style = Style::formal) {
  auto table = detail::table_for(style);
  detail::parsed p = detail::parse_number(n);
  std::string out = detail::cardinal(p.digits, table, detail::hundred_for(style));
  if (p.frac) {
    out += ' ';
    out += tables::POINT;
    for (char c : *p.frac) {
      out += ' ';
      out += table[c - '0'];
    }
  }
  if (p.negative)
    out = std::string(negative_style == Style::formal ? tables::NEGATIVE_FORMAL : tables::NEGATIVE_COLLOQUIAL) +
          " " + out;
  return out;
}
template <class Int, detail::if_int<Int> = 0>
inline std::string words(Int n, Style style = Style::colloquial, Style negative_style = Style::formal) {
  return words(std::to_string(n), style, negative_style);
}

/// Ordinal: প্রথম, দ্বিতীয় ... এগারোতম; with short_form: ১ম, ২য় ... ১১তম.
inline std::string ordinal(std::string_view n, bool short_form = false) {
  detail::parsed p = detail::parse_integer(n);
  if (p.negative || p.digits == "0") throw out_of_range_error("ordinal needs n >= 1, got \"" + std::string(n) + "\"");
  long k = detail::small_int(p.digits);
  if (k <= 10) return (short_form ? tables::ORDINALS_SHORT : tables::ORDINALS)[k - 1];
  if (short_form) return detail::en_to_bn(p.digits) + tables::ORDINAL_SUFFIX;
  return detail::cardinal(p.digits, tables::NUMBERS, tables::HUNDRED_COLLOQUIAL) + tables::ORDINAL_SUFFIX;
}
template <class Int, detail::if_int<Int> = 0>
inline std::string ordinal(Int n, bool short_form = false) {
  return ordinal(std::to_string(n), short_form);
}

/// Read a year the way it is spoken: 1971 → উনিশশো একাত্তর, 2026 → দুই হাজার ছাব্বিশ.
inline std::string year(std::string_view n, YearMode mode = YearMode::automatic) {
  detail::parsed p = detail::parse_integer(n);
  if (p.negative) throw out_of_range_error("year must not be negative, got \"" + std::string(n) + "\"");
  return detail::year_words(p.digits, mode);
}
template <class Int, detail::if_int<Int> = 0>
inline std::string year(Int n, YearMode mode = YearMode::automatic) {
  return year(std::to_string(n), mode);
}

/// Bangla date: date("28", "11") → আঠাশে নভেম্বর.
inline std::string date(std::string_view day, std::string_view month,
                        std::optional<std::string_view> year_ = std::nullopt,
                        DateStyle style = DateStyle::spoken) {
  detail::parsed dp = detail::parse_integer(day);
  detail::parsed mp = detail::parse_integer(month);
  long m = mp.negative ? -1 : detail::small_int(mp.digits);
  if (m < 1 || m > 12) throw out_of_range_error("month must be 1-12, got \"" + std::string(month) + "\"");
  std::optional<std::string> y_digits;
  if (year_) {
    detail::parsed yp = detail::parse_integer(*year_);
    if (yp.negative || yp.digits == "0")
      throw out_of_range_error("year must be >= 1, got \"" + std::string(*year_) + "\"");
    y_digits = yp.digits;
  }
  long d = dp.negative ? -1 : detail::small_int(dp.digits);
  int max_day = tables::MONTH_DAYS[m - 1];
  if (m == 2 && y_digits) {
    const std::string& yd = *y_digits;
    int y = std::stoi(yd.size() > 4 ? yd.substr(yd.size() - 4) : yd);
    if (!(y % 4 == 0 && (y % 100 != 0 || y % 400 == 0))) max_day = 28;
  }
  if (d < 1 || d > max_day)
    throw out_of_range_error("day \"" + std::string(day) + "\" is not valid for month " + std::to_string(m));

  std::string out;
  if (style == DateStyle::short_form) out = detail::en_to_bn(std::to_string(d)) + tables::DAY_SUFFIX_SHORT[d];
  else if (d <= 4) out = tables::SPOKEN_DAYS[d];
  else out = std::string(tables::NUMBERS[d]) + tables::DAY_SUFFIX_SPOKEN[d];
  out += ' ';
  out += tables::MONTHS[m - 1];
  if (y_digits) {
    out += ' ';
    out += style == DateStyle::short_form ? detail::en_to_bn(*y_digits)
                                          : detail::year_words(*y_digits, YearMode::automatic);
  }
  return out;
}
/// Bangla date: date(28, 11) → আঠাশে নভেম্বর; date(16, 12, 1971) → ষোলোই ডিসেম্বর উনিশশো একাত্তর.
inline std::string date(long long day, long long month, std::optional<long long> year_ = std::nullopt,
                        DateStyle style = DateStyle::spoken) {
  std::string y = year_ ? std::to_string(*year_) : std::string();
  return date(std::to_string(day), std::to_string(month),
              year_ ? std::optional<std::string_view>(y) : std::nullopt, style);
}

/// Taka and paisa: currency("1250.50") → এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা.
inline std::string currency(std::string_view amount, bool cheque = false, Style style = Style::colloquial) {
  auto table = detail::table_for(style);
  detail::parsed p = detail::parse_number(amount);
  if (p.negative)
    throw out_of_range_error("currency amount must not be negative, got \"" + std::string(amount) + "\"");
  std::string taka = p.digits;
  std::string f = p.frac.value_or("");
  if (f.size() < 2) f.append(2 - f.size(), '0');
  int paisa = (f[0] - '0') * 10 + (f[1] - '0');
  if (f.size() > 2 && f[2] >= '5') ++paisa;
  if (paisa == 100) {
    paisa = 0;
    taka = detail::increment(taka);
  }
  std::string out;
  if (taka != "0" || paisa == 0) {
    out = detail::cardinal(taka, table, detail::hundred_for(style)) + " " + tables::TAKA;
    if (paisa > 0) out += std::string(" ") + table[paisa] + " " + tables::PAISA;
  } else {
    out = std::string(table[paisa]) + " " + tables::PAISA;
  }
  if (cheque) out += std::string(" ") + tables::CHEQUE_SUFFIX;
  return out;
}
template <class Int, detail::if_int<Int> = 0>
inline std::string currency(Int amount, bool cheque = false, Style style = Style::colloquial) {
  return currency(std::to_string(amount), cheque, style);
}

/// Replace ASCII digits 0-9 with Bangla digits ০-৯; everything else is untouched.
inline std::string to_bn_digits(std::string_view s) { return detail::en_to_bn(s); }
template <class Int, detail::if_int<Int> = 0>
inline std::string to_bn_digits(Int n) {
  return detail::en_to_bn(std::to_string(n));
}

/// Replace Bangla digits ০-৯ with ASCII digits 0-9; everything else is untouched.
inline std::string to_en_digits(std::string_view s) { return detail::bn_to_en(s); }

}  // namespace bnspellnum

#endif  // BNSPELLNUM_HPP
