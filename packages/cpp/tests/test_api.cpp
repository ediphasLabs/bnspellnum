// C++-specific API checks: overload resolution and exception hierarchy.
#include <cassert>
#include <cstdint>
#include <iostream>
#include <limits>

#include "bnspellnum/bnspellnum.hpp"

namespace b = bnspellnum;

#define CHECK(expr)                                                     \
  do {                                                                  \
    if (!(expr)) {                                                      \
      std::cerr << __FILE__ << ":" << __LINE__ << ": " #expr "\n";      \
      return 1;                                                         \
    }                                                                   \
  } while (0)

int main() {
  CHECK(b::words(5) == b::words("5"));
  CHECK(b::words(5u) == b::words(std::int8_t{5}));
  CHECK(b::words(std::numeric_limits<long long>::min()) == b::words("-9223372036854775808"));
  CHECK(b::words(std::numeric_limits<unsigned long long>::max()) == b::words("18446744073709551615"));
  CHECK(b::words(std::string("12")) == b::words(12));
  CHECK(b::date(16, 12, 1971) == b::date("16", "12", std::string_view("1971")));
  CHECK(b::currency(1250, true) == b::currency("1250", true));
  CHECK(b::to_bn_digits(2026) == b::to_bn_digits("2026"));
  CHECK(b::ordinal(2, true) == b::ordinal("2", true));
  try {
    b::words("abc");
    return 1;
  } catch (const b::error& e) {
    CHECK(dynamic_cast<const b::invalid_input_error*>(&e) != nullptr);
  }
  try {
    b::ordinal(0);
    return 1;
  } catch (const std::invalid_argument&) {
  }
  std::cout << "api checks passed\n";
  return 0;
}
