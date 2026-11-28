using System;
using System.Collections.Generic;
using System.Globalization;
using System.Numerics;
using System.Text;
using System.Text.RegularExpressions;

namespace Ediphas.BnSpellNum
{
    /// <summary><c>Colloquial</c>: দুইশো / মাইনাস. <c>Formal</c>: দুইশত / ঋণাত্মক.</summary>
    public enum Style { Colloquial, Formal }

    /// <summary><c>Auto</c>: 1971 → উনিশশো একাত্তর. <c>Cardinal</c>: always <see cref="BnSpell.Words(long, Style, Style)"/>.</summary>
    public enum YearMode { Auto, Cardinal }

    /// <summary><c>Spoken</c>: আঠাশে নভেম্বর. <c>Short</c>: ২৮শে নভেম্বর.</summary>
    public enum DateStyle { Spoken, Short }

    /// <summary>
    /// Spell out numbers in Bangla. A direct port of spec/SPEC.md; keep it
    /// structurally parallel with the other ports. Arithmetic is done on digit
    /// strings, so integers of any size work.
    /// </summary>
    public static class BnSpell
    {
        /// <summary>Package version.</summary>
        public const string Version = "0.1.0";

        /// <summary>Version of spec/SPEC.md this package implements.</summary>
        public const string SpecVersion = Tables.SpecVersion;

        private static readonly Regex NumberRe = new Regex(@"\A-?[0-9]+(?:,[0-9]+)*(?:\.[0-9]+)?\z", RegexOptions.CultureInvariant);
        private static readonly char[] Ws = { ' ', '\t', '\n', '\r', '\f', '\v' };

        // ------------------------------------------------------------------ //
        // Public API
        // ------------------------------------------------------------------ //

        /// <summary>Spell an integer in Bangla words: 1250000 → বারো লাখ পঞ্চাশ হাজার.</summary>
        public static string Words(long n, Style style = Style.Colloquial, Style negativeStyle = Style.Formal)
            => Words(n.ToString(CultureInfo.InvariantCulture), style, negativeStyle);

        /// <summary>Spell an integer of any size in Bangla words.</summary>
        public static string Words(BigInteger n, Style style = Style.Colloquial, Style negativeStyle = Style.Formal)
            => Words(n.ToString(CultureInfo.InvariantCulture), style, negativeStyle);

        /// <summary>Spell a decimal, keeping its scale: 1.50m → এক দশমিক পাঁচ শূন্য.</summary>
        public static string Words(decimal n, Style style = Style.Colloquial, Style negativeStyle = Style.Formal)
            => Words(n.ToString(CultureInfo.InvariantCulture), style, negativeStyle);

        /// <summary>
        /// Spell a numeric string (ASCII or Bangla digits, optional '-', ',' separators and '.' fraction).
        /// </summary>
        public static string Words(string n, Style style = Style.Colloquial, Style negativeStyle = Style.Formal)
        {
            string[] table = TableFor(style);
            Parsed p = ParseNumber(n);
            var sb = new StringBuilder(Cardinal(p.Digits, table, HundredFor(style)));
            if (p.Frac != null)
            {
                sb.Append(' ').Append(Tables.POINT);
                foreach (char c in p.Frac) sb.Append(' ').Append(table[c - '0']);
            }
            string out_ = sb.ToString();
            if (p.Negative)
                out_ = (negativeStyle == Style.Formal ? Tables.NEGATIVE_FORMAL : Tables.NEGATIVE_COLLOQUIAL) + " " + out_;
            return out_;
        }

        /// <summary>Ordinal: প্রথম, দ্বিতীয় ... এগারোতম; with <paramref name="shortForm"/>: ১ম, ২য় ... ১১তম.</summary>
        public static string Ordinal(long n, bool shortForm = false)
            => Ordinal(n.ToString(CultureInfo.InvariantCulture), shortForm);

        /// <inheritdoc cref="Ordinal(long, bool)"/>
        public static string Ordinal(string n, bool shortForm = false)
        {
            Parsed p = ParseInteger(n);
            if (p.Negative || p.Digits == "0") throw new OutOfRangeException($"ordinal needs n >= 1, got \"{n}\"");
            long k = SmallInt(p.Digits);
            if (k <= 10) return (shortForm ? Tables.ORDINALS_SHORT : Tables.ORDINALS)[k - 1];
            if (shortForm) return ToBnDigits(p.Digits) + Tables.ORDINAL_SUFFIX;
            return Cardinal(p.Digits, Tables.NUMBERS, Tables.HUNDRED_COLLOQUIAL) + Tables.ORDINAL_SUFFIX;
        }

        /// <summary>Read a year the way it is spoken: 1971 → উনিশশো একাত্তর, 2026 → দুই হাজার ছাব্বিশ.</summary>
        public static string Year(long n, YearMode mode = YearMode.Auto)
            => Year(n.ToString(CultureInfo.InvariantCulture), mode);

        /// <inheritdoc cref="Year(long, YearMode)"/>
        public static string Year(string n, YearMode mode = YearMode.Auto)
        {
            Parsed p = ParseInteger(n);
            if (p.Negative) throw new OutOfRangeException($"year must not be negative, got \"{n}\"");
            return YearWords(p.Digits, mode);
        }

        /// <summary>Bangla date: Date(28, 11) → আঠাশে নভেম্বর; Date(16, 12, 1971) → ষোলোই ডিসেম্বর উনিশশো একাত্তর.</summary>
        public static string Date(int day, int month, int? year = null, DateStyle style = DateStyle.Spoken)
            => Date(day.ToString(CultureInfo.InvariantCulture), month.ToString(CultureInfo.InvariantCulture),
                    year?.ToString(CultureInfo.InvariantCulture), style);

        /// <inheritdoc cref="Date(int, int, int?, DateStyle)"/>
        public static string Date(string day, string month, string? year = null, DateStyle style = DateStyle.Spoken)
        {
            Parsed dp = ParseInteger(day);
            Parsed mp = ParseInteger(month);
            long m = mp.Negative ? -1 : SmallInt(mp.Digits);
            if (m < 1 || m > 12) throw new OutOfRangeException($"month must be 1-12, got \"{month}\"");
            string? yDigits = null;
            if (year != null)
            {
                Parsed yp = ParseInteger(year);
                if (yp.Negative || yp.Digits == "0") throw new OutOfRangeException($"year must be >= 1, got \"{year}\"");
                yDigits = yp.Digits;
            }
            long d = dp.Negative ? -1 : SmallInt(dp.Digits);
            int maxDay = Tables.MONTH_DAYS[m - 1];
            if (m == 2 && yDigits != null)
            {
                int y = int.Parse(yDigits.Length > 4 ? yDigits.Substring(yDigits.Length - 4) : yDigits, CultureInfo.InvariantCulture);
                if (!(y % 4 == 0 && (y % 100 != 0 || y % 400 == 0))) maxDay = 28;
            }
            if (d < 1 || d > maxDay) throw new OutOfRangeException($"day \"{day}\" is not valid for month {m}");

            string out_;
            if (style == DateStyle.Short) out_ = ToBnDigits(d.ToString(CultureInfo.InvariantCulture)) + Tables.DAY_SUFFIX_SHORT[d];
            else if (d <= 4) out_ = Tables.SPOKEN_DAYS[d];
            else out_ = Tables.NUMBERS[d] + Tables.DAY_SUFFIX_SPOKEN[d];
            out_ += " " + Tables.MONTHS[m - 1];
            if (yDigits != null)
                out_ += " " + (style == DateStyle.Short ? ToBnDigits(yDigits) : YearWords(yDigits, YearMode.Auto));
            return out_;
        }

        /// <summary>Taka and paisa: 1250.50m → এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা.</summary>
        public static string Currency(decimal amount, bool cheque = false, Style style = Style.Colloquial)
            => Currency(amount.ToString(CultureInfo.InvariantCulture), cheque, style);

        /// <inheritdoc cref="Currency(decimal, bool, Style)"/>
        public static string Currency(long amount, bool cheque = false, Style style = Style.Colloquial)
            => Currency(amount.ToString(CultureInfo.InvariantCulture), cheque, style);

        /// <inheritdoc cref="Currency(decimal, bool, Style)"/>
        public static string Currency(string amount, bool cheque = false, Style style = Style.Colloquial)
        {
            string[] table = TableFor(style);
            Parsed p = ParseNumber(amount);
            if (p.Negative) throw new OutOfRangeException($"currency amount must not be negative, got \"{amount}\"");
            string taka = p.Digits;
            string f = (p.Frac ?? "").PadRight(2, '0');
            int paisa = (f[0] - '0') * 10 + (f[1] - '0');
            if (f.Length > 2 && f[2] >= '5') paisa++;
            if (paisa == 100)
            {
                paisa = 0;
                taka = Increment(taka);
            }
            string out_;
            if (taka != "0" || paisa == 0)
            {
                out_ = Cardinal(taka, table, HundredFor(style)) + " " + Tables.TAKA;
                if (paisa > 0) out_ += " " + table[paisa] + " " + Tables.PAISA;
            }
            else
            {
                out_ = table[paisa] + " " + Tables.PAISA;
            }
            if (cheque) out_ += " " + Tables.CHEQUE_SUFFIX;
            return out_;
        }

        /// <summary>Replace ASCII digits 0-9 with Bangla digits ০-৯; everything else is untouched.</summary>
        public static string ToBnDigits(string s)
        {
            if (s == null) throw new InvalidInputException("input must not be null");
            var sb = new StringBuilder(s.Length);
            foreach (char c in s) sb.Append(c >= '0' && c <= '9' ? (char)('০' + (c - '0')) : c);
            return sb.ToString();
        }

        /// <inheritdoc cref="ToBnDigits(string)"/>
        public static string ToBnDigits(long n) => ToBnDigits(n.ToString(CultureInfo.InvariantCulture));

        /// <summary>Replace Bangla digits ০-৯ with ASCII digits 0-9; everything else is untouched.</summary>
        public static string ToEnDigits(string s)
        {
            if (s == null) throw new InvalidInputException("input must not be null");
            var sb = new StringBuilder(s.Length);
            foreach (char c in s) sb.Append(c >= '০' && c <= '৯' ? (char)('0' + (c - '০')) : c);
            return sb.ToString();
        }

        // ------------------------------------------------------------------ //
        // Helpers
        // ------------------------------------------------------------------ //

        private sealed class Parsed
        {
            public bool Negative;
            public string Digits = "0";
            public string? Frac;
        }

        private static Parsed ParseNumber(string value)
        {
            if (value == null) throw new InvalidInputException("input must not be null");
            string s = ToEnDigits(value.Trim(Ws));
            if (!NumberRe.IsMatch(s)) throw new InvalidInputException($"not a valid number: \"{value}\"");
            var p = new Parsed { Negative = s[0] == '-' };
            if (p.Negative) s = s.Substring(1);
            s = s.Replace(",", "");
            int dot = s.IndexOf('.');
            string intPart = dot < 0 ? s : s.Substring(0, dot);
            p.Frac = dot < 0 ? null : s.Substring(dot + 1);
            string digits = intPart.TrimStart('0');
            p.Digits = digits.Length == 0 ? "0" : digits;
            if (p.Digits == "0" && (p.Frac == null || p.Frac.Trim('0').Length == 0)) p.Negative = false;
            return p;
        }

        private static Parsed ParseInteger(string value)
        {
            Parsed p = ParseNumber(value);
            if (p.Frac != null) throw new InvalidInputException($"expected an integer: \"{value}\"");
            return p;
        }

        private static long SmallInt(string digits)
            => digits.Length <= 9 ? long.Parse(digits, CultureInfo.InvariantCulture) : 1000000000L;

        private static string[] TableFor(Style style) => style == Style.Formal ? Tables.NUMBERS_FORMAL : Tables.NUMBERS;

        private static string HundredFor(Style style) => style == Style.Formal ? Tables.HUNDRED_FORMAL : Tables.HUNDRED_COLLOQUIAL;

        private static string Cardinal(string d, string[] table, string hundred)
        {
            if (d.Length <= 2) return table[int.Parse(d, CultureInfo.InvariantCulture)];
            var parts = new List<string>();
            if (d.Length > 7)
            {
                parts.Add(Cardinal(d.Substring(0, d.Length - 7), table, hundred));
                parts.Add(Tables.CRORE);
                d = d.Substring(d.Length - 7);
            }
            int r = int.Parse(d, CultureInfo.InvariantCulture);
            if (r >= 100000)
            {
                parts.Add(table[r / 100000]);
                parts.Add(Tables.LAKH);
                r %= 100000;
            }
            if (r >= 1000)
            {
                parts.Add(table[r / 1000]);
                parts.Add(Tables.THOUSAND);
                r %= 1000;
            }
            if (r >= 100)
            {
                parts.Add(table[r / 100] + hundred);
                r %= 100;
            }
            if (r > 0) parts.Add(table[r]);
            return string.Join(" ", parts);
        }

        private static string Increment(string d)
        {
            char[] digits = d.ToCharArray();
            for (int i = digits.Length - 1; i >= 0; i--)
            {
                if (digits[i] == '9')
                {
                    digits[i] = '0';
                }
                else
                {
                    digits[i]++;
                    return new string(digits);
                }
            }
            return "1" + new string(digits);
        }

        private static string YearWords(string digits, YearMode mode)
        {
            if (mode == YearMode.Auto && digits.Length == 4 && digits[0] == '1' && digits[1] != '0')
            {
                int hi = int.Parse(digits.Substring(0, 2), CultureInfo.InvariantCulture);
                int lo = int.Parse(digits.Substring(2), CultureInfo.InvariantCulture);
                string out_ = Tables.NUMBERS[hi] + Tables.HUNDRED_COLLOQUIAL;
                return lo > 0 ? out_ + " " + Tables.NUMBERS[lo] : out_;
            }
            return Cardinal(digits, Tables.NUMBERS, Tables.HUNDRED_COLLOQUIAL);
        }
    }
}
