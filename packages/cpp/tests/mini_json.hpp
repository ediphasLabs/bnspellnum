// Minimal JSON reader for the test runner only (keeps the tests dependency-free).
#pragma once
#include <cstdint>
#include <map>
#include <memory>
#include <stdexcept>
#include <string>
#include <vector>

namespace mini_json {

struct Value {
  enum Kind { Null, Bool, Int, String, Array, Object } kind = Null;
  bool b = false;
  long long i = 0;
  std::string s;
  std::vector<Value> arr;
  std::map<std::string, Value> obj;

  bool has(const std::string& k) const { return kind == Object && obj.count(k); }
  const Value& operator[](const std::string& k) const { return obj.at(k); }
  const Value& operator[](std::size_t n) const { return arr.at(n); }
};

class Parser {
 public:
  explicit Parser(const std::string& text) : t_(text) {}
  Value parse() {
    Value v = value();
    ws();
    if (p_ != t_.size()) fail("trailing data");
    return v;
  }

 private:
  const std::string& t_;
  std::size_t p_ = 0;

  [[noreturn]] void fail(const char* m) { throw std::runtime_error(std::string("json: ") + m + " at " + std::to_string(p_)); }
  void ws() { while (p_ < t_.size() && (t_[p_] == ' ' || t_[p_] == '\n' || t_[p_] == '\r' || t_[p_] == '\t')) ++p_; }
  bool lit(const char* w) {
    std::string s(w);
    if (t_.compare(p_, s.size(), s) == 0) { p_ += s.size(); return true; }
    return false;
  }
  static void utf8(std::string& out, unsigned cp) {
    if (cp < 0x80) out += char(cp);
    else if (cp < 0x800) { out += char(0xC0 | (cp >> 6)); out += char(0x80 | (cp & 0x3F)); }
    else if (cp < 0x10000) { out += char(0xE0 | (cp >> 12)); out += char(0x80 | ((cp >> 6) & 0x3F)); out += char(0x80 | (cp & 0x3F)); }
    else { out += char(0xF0 | (cp >> 18)); out += char(0x80 | ((cp >> 12) & 0x3F)); out += char(0x80 | ((cp >> 6) & 0x3F)); out += char(0x80 | (cp & 0x3F)); }
  }
  unsigned hex4() {
    if (p_ + 4 > t_.size()) fail("bad \\u");
    unsigned v = std::stoul(t_.substr(p_, 4), nullptr, 16);
    p_ += 4;
    return v;
  }
  std::string str() {
    ++p_;  // opening quote
    std::string out;
    while (true) {
      if (p_ >= t_.size()) fail("unterminated string");
      char c = t_[p_++];
      if (c == '"') return out;
      if (c != '\\') { out += c; continue; }
      char e = t_[p_++];
      switch (e) {
        case '"': out += '"'; break;
        case '\\': out += '\\'; break;
        case '/': out += '/'; break;
        case 'b': out += '\b'; break;
        case 'f': out += '\f'; break;
        case 'n': out += '\n'; break;
        case 'r': out += '\r'; break;
        case 't': out += '\t'; break;
        case 'u': {
          unsigned cp = hex4();
          if (cp >= 0xD800 && cp < 0xDC00 && lit("\\u")) cp = 0x10000 + ((cp - 0xD800) << 10) + (hex4() - 0xDC00);
          utf8(out, cp);
          break;
        }
        default: fail("bad escape");
      }
    }
  }
  Value value() {
    ws();
    Value v;
    if (p_ >= t_.size()) fail("unexpected end");
    char c = t_[p_];
    if (c == '{') {
      v.kind = Value::Object;
      ++p_;
      ws();
      if (t_[p_] == '}') { ++p_; return v; }
      while (true) {
        ws();
        std::string k = str();
        ws();
        if (t_[p_++] != ':') fail("expected :");
        v.obj[k] = value();
        ws();
        char d = t_[p_++];
        if (d == '}') return v;
        if (d != ',') fail("expected , or }");
      }
    }
    if (c == '[') {
      v.kind = Value::Array;
      ++p_;
      ws();
      if (t_[p_] == ']') { ++p_; return v; }
      while (true) {
        v.arr.push_back(value());
        ws();
        char d = t_[p_++];
        if (d == ']') return v;
        if (d != ',') fail("expected , or ]");
      }
    }
    if (c == '"') { v.kind = Value::String; v.s = str(); return v; }
    if (lit("true")) { v.kind = Value::Bool; v.b = true; return v; }
    if (lit("false")) { v.kind = Value::Bool; return v; }
    if (lit("null")) return v;
    std::size_t start = p_;
    if (t_[p_] == '-') ++p_;
    while (p_ < t_.size() && t_[p_] >= '0' && t_[p_] <= '9') ++p_;
    if (p_ == start) fail("unexpected character");
    if (p_ < t_.size() && (t_[p_] == '.' || t_[p_] == 'e' || t_[p_] == 'E')) fail("only integers are supported");
    v.kind = Value::Int;
    v.i = std::stoll(t_.substr(start, p_ - start));
    return v;
  }
};

inline Value parse(const std::string& text) { return Parser(text).parse(); }

}  // namespace mini_json
