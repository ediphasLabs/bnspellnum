// Runs every shared conformance vector in spec/vectors against the C++ port.
#include <algorithm>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>

#include "bnspellnum/bnspellnum.hpp"
#include "mini_json.hpp"

namespace fs = std::filesystem;
namespace b = bnspellnum;
using mini_json::Value;

#ifndef BNSPELLNUM_VECTORS_DIR
#define BNSPELLNUM_VECTORS_DIR "../../spec/vectors"
#endif

static std::string opt_str(const Value& o, const char* k, const char* def) { return o.has(k) ? o[k].s : def; }
static bool opt_bool(const Value& o, const char* k) { return o.has(k) && o[k].b; }

// Options in the vectors are strings; unknown values must raise InvalidInput, as in the dynamic ports.
static b::Style style_of(const std::string& s) {
  if (s == "colloquial") return b::Style::colloquial;
  if (s == "formal") return b::Style::formal;
  throw b::invalid_input_error("unknown style " + s);
}

template <class F>
static std::string with_input(const Value& in, F f) {
  return in.kind == Value::Int ? f(in.i) : f(std::string_view(in.s));
}

static std::string call(const std::string& fn, const Value& in, const Value& o) {
  if (fn == "words") {
    auto st = style_of(opt_str(o, "style", "colloquial"));
    auto ns = style_of(opt_str(o, "negative_style", "formal"));
    return with_input(in, [&](auto v) { return b::words(v, st, ns); });
  }
  if (fn == "ordinal") return with_input(in, [&](auto v) { return b::ordinal(v, opt_bool(o, "short")); });
  if (fn == "year") {
    std::string m = opt_str(o, "mode", "auto");
    if (m != "auto" && m != "cardinal") throw b::invalid_input_error("unknown mode");
    auto mode = m == "auto" ? b::YearMode::automatic : b::YearMode::cardinal;
    return with_input(in, [&](auto v) { return b::year(v, mode); });
  }
  if (fn == "date") {
    std::string s = opt_str(o, "style", "spoken");
    if (s != "spoken" && s != "short") throw b::invalid_input_error("unknown date style");
    auto ds = s == "short" ? b::DateStyle::short_form : b::DateStyle::spoken;
    auto txt = [](const Value& v) { return v.kind == Value::Int ? std::to_string(v.i) : v.s; };
    if (in[0].kind == Value::Int && in[1].kind == Value::Int && (in.arr.size() < 3 || in[2].kind == Value::Int)) {
      std::optional<long long> y;
      if (in.arr.size() > 2) y = in[2].i;
      return b::date(in[0].i, in[1].i, y, ds);
    }
    std::string d = txt(in[0]), m = txt(in[1]), y = in.arr.size() > 2 ? txt(in[2]) : "";
    return b::date(d, m, in.arr.size() > 2 ? std::optional<std::string_view>(y) : std::nullopt, ds);
  }
  if (fn == "currency") {
    bool cheque = opt_bool(o, "cheque");
    auto st = style_of(opt_str(o, "style", "colloquial"));
    return with_input(in, [&](auto v) { return b::currency(v, cheque, st); });
  }
  if (fn == "to_bn_digits") return b::to_bn_digits(in.s);
  if (fn == "to_en_digits") return b::to_en_digits(in.s);
  throw std::runtime_error("unknown function " + fn);
}

int main(int argc, char** argv) {
  fs::path dir = argc > 1 ? fs::path(argv[1]) : fs::path(BNSPELLNUM_VECTORS_DIR);
  std::vector<fs::path> files;
  for (auto& e : fs::directory_iterator(dir))
    if (e.path().extension() == ".json") files.push_back(e.path());
  std::sort(files.begin(), files.end());

  int passed = 0, failed = 0;
  for (auto& file : files) {
    std::ifstream f(file, std::ios::binary);
    std::stringstream ss;
    ss << f.rdbuf();
    Value data = mini_json::parse(ss.str());
    const auto& cases = data["cases"].arr;
    for (std::size_t i = 0; i < cases.size(); ++i) {
      const Value& c = cases[i];
      std::string fn = c.has("function") ? c["function"].s : data["function"].s;
      std::string label = file.filename().string() + "[" + std::to_string(i) + "] " + fn;
      std::string got, err;
      try {
        got = call(fn, c["input"], c["options"]);
      } catch (const b::out_of_range_error&) {
        err = "OutOfRange";
      } catch (const b::invalid_input_error&) {
        err = "InvalidInput";
      }
      bool ok = c.has("error") ? err == c["error"].s : (err.empty() && got == c["expected"].s);
      if (ok) {
        ++passed;
      } else {
        ++failed;
        std::cerr << "FAIL " << label << "\n  expected: "
                  << (c.has("error") ? "error " + c["error"].s : c["expected"].s) << "\n  got:      "
                  << (err.empty() ? got : "error " + err) << "\n";
      }
    }
  }
  std::cout << passed << " passed, " << failed << " failed\n";
  return failed == 0 && passed > 500 ? 0 : 1;
}
