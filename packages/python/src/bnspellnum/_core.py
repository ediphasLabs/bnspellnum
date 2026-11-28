"""bnspellnum core. A direct port of spec/SPEC.md; keep it structurally parallel
with the other language ports."""
from __future__ import annotations

import re
from decimal import Decimal
from typing import Optional, Tuple, Union

from . import _tables as T

Number = Union[int, str, Decimal]

__all__ = [
    "BnSpellNumError", "InvalidInputError", "OutOfRangeError",
    "words", "ordinal", "year", "date", "currency", "to_bn_digits", "to_en_digits",
]


class BnSpellNumError(ValueError):
    """Base class for every error raised by bnspellnum."""

    code = "Error"


class InvalidInputError(BnSpellNumError):
    """The input is malformed (bad type, bad string, unknown option...)."""

    code = "InvalidInput"


class OutOfRangeError(BnSpellNumError):
    """The input is well-formed but outside the allowed range."""

    code = "OutOfRange"


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
_NUMBER_RE = re.compile(r"-?[0-9]+(?:,[0-9]+)*(?:\.[0-9]+)?")
_WS = " \t\n\r\f\v"
_BN_TO_EN = {ord(bn): en for bn, en in zip(T.BN_DIGITS, "0123456789")}
_EN_TO_BN = {ord(en): bn for en, bn in zip("0123456789", T.BN_DIGITS)}


def _parse_number(value: object) -> Tuple[bool, str, Optional[str]]:
    """Return (negative, int_digits, frac_digits) per SPEC §2."""
    if isinstance(value, bool):
        raise InvalidInputError("booleans are not numbers")
    if isinstance(value, int):
        s = str(value)
    elif isinstance(value, Decimal):
        if not value.is_finite():
            raise InvalidInputError(f"non-finite Decimal: {value}")
        s = format(value, "f")
    elif isinstance(value, str):
        s = value.strip(_WS).translate(_BN_TO_EN)
    elif isinstance(value, float):
        raise InvalidInputError("floats are not accepted; pass a str or Decimal for exact values")
    else:
        raise InvalidInputError(f"unsupported input type: {type(value).__name__}")

    if not _NUMBER_RE.fullmatch(s):
        raise InvalidInputError(f"not a valid number: {value!r}")
    negative = s.startswith("-")
    if negative:
        s = s[1:]
    s = s.replace(",", "")
    int_part, _, frac = s.partition(".")
    int_part = int_part.lstrip("0") or "0"
    frac_digits = frac if "." in s else None
    if int_part == "0" and (frac_digits is None or frac_digits.strip("0") == ""):
        negative = False
    return negative, int_part, frac_digits


def _parse_integer(value: object) -> Tuple[bool, str]:
    negative, digits, frac = _parse_number(value)
    if frac is not None:
        raise InvalidInputError(f"expected an integer: {value!r}")
    return negative, digits


def _small_int(digits: str) -> int:
    """Convert a digit string we only need to compare against small bounds."""
    return int(digits) if len(digits) <= 9 else 10**9


def _option(name: str, value: str, allowed: Tuple[str, ...]) -> str:
    if value not in allowed:
        raise InvalidInputError(f"{name} must be one of {allowed}, got {value!r}")
    return value


def _cardinal(d: str, table: Tuple[str, ...], hundred: str) -> str:
    """SPEC §4. ``d`` is a digit string with no leading zeros."""
    if len(d) <= 2:
        return table[int(d)]
    parts = []
    if len(d) > 7:
        parts += [_cardinal(d[:-7], table, hundred), T.CRORE]
        d = d[-7:]
    r = int(d)
    if r >= 100000:
        parts += [table[r // 100000], T.LAKH]
        r %= 100000
    if r >= 1000:
        parts += [table[r // 1000], T.THOUSAND]
        r %= 1000
    if r >= 100:
        parts.append(table[r // 100] + hundred)
        r %= 100
    if r > 0:
        parts.append(table[r])
    return " ".join(parts)


def _style_tables(style: str) -> Tuple[Tuple[str, ...], str]:
    _option("style", style, ("colloquial", "formal"))
    if style == "formal":
        return T.NUMBERS_FORMAL, T.HUNDRED_FORMAL
    return T.NUMBERS, T.HUNDRED_COLLOQUIAL


def _increment(d: str) -> str:
    """Add one to a non-negative digit string."""
    digits = list(d)
    i = len(digits) - 1
    while i >= 0:
        if digits[i] == "9":
            digits[i] = "0"
            i -= 1
        else:
            digits[i] = chr(ord(digits[i]) + 1)
            return "".join(digits)
    return "1" + "".join(digits)


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #
def words(n: Number, style: str = "colloquial", negative_style: str = "formal") -> str:
    """Spell a number (integer or decimal) in Bangla words.

    >>> words(1250000)
    'বারো লাখ পঞ্চাশ হাজার'
    >>> words("3.25")
    'তিন দশমিক দুই পাঁচ'
    """
    table, hundred = _style_tables(style)
    _option("negative_style", negative_style, ("formal", "colloquial"))
    negative, digits, frac = _parse_number(n)
    out = _cardinal(digits, table, hundred)
    if frac is not None:
        out += " " + T.POINT + " " + " ".join(table[int(c)] for c in frac)
    if negative:
        neg = T.NEGATIVE_FORMAL if negative_style == "formal" else T.NEGATIVE_COLLOQUIAL
        out = neg + " " + out
    return out


def ordinal(n: Union[int, str], short: bool = False) -> str:
    """Ordinal form: প্রথম, দ্বিতীয় ... এগারোতম. ``short=True`` gives ১ম, ২য় ... ১১তম."""
    negative, digits = _parse_integer(n)
    if negative or digits == "0":
        raise OutOfRangeError(f"ordinal needs n >= 1, got {n!r}")
    k = _small_int(digits)
    if k <= 10:
        return (T.ORDINALS_SHORT if short else T.ORDINALS)[k - 1]
    if short:
        return to_bn_digits(digits) + T.ORDINAL_SUFFIX
    return _cardinal(digits, T.NUMBERS, T.HUNDRED_COLLOQUIAL) + T.ORDINAL_SUFFIX


def year(n: Union[int, str], mode: str = "auto") -> str:
    """Read a year the way it is spoken: 1971 → উনিশশো একাত্তর, 2026 → দুই হাজার ছাব্বিশ."""
    _option("mode", mode, ("auto", "cardinal"))
    negative, digits = _parse_integer(n)
    if negative:
        raise OutOfRangeError(f"year must not be negative, got {n!r}")
    return _year(digits, mode)


def _year(digits: str, mode: str) -> str:
    if mode == "auto" and len(digits) == 4 and digits[0] == "1" and digits[1] != "0":
        hi, lo = int(digits[:2]), int(digits[2:])
        out = T.NUMBERS[hi] + T.HUNDRED_COLLOQUIAL
        return out + " " + T.NUMBERS[lo] if lo > 0 else out
    return _cardinal(digits, T.NUMBERS, T.HUNDRED_COLLOQUIAL)


def date(day: Union[int, str], month: Union[int, str],
         year: Optional[Union[int, str]] = None, style: str = "spoken") -> str:
    """Bangla date: date(28, 11) → আঠাশে নভেম্বর; style="short" → ২৮শে নভেম্বর."""
    _option("style", style, ("spoken", "short"))
    year_ = year
    d_neg, d_digits = _parse_integer(day)
    m_neg, m_digits = _parse_integer(month)
    m = -1 if m_neg else _small_int(m_digits)
    if not 1 <= m <= 12:
        raise OutOfRangeError(f"month must be 1-12, got {month!r}")
    y_digits = None
    if year_ is not None:
        y_neg, y_digits = _parse_integer(year_)
        if y_neg or y_digits == "0":
            raise OutOfRangeError(f"year must be >= 1, got {year_!r}")
    d = -1 if d_neg else _small_int(d_digits)
    max_day = T.MONTH_DAYS[m - 1]
    if m == 2 and y_digits is not None:
        y = int(y_digits[-4:])
        if not (y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)):
            max_day = 28
    if not 1 <= d <= max_day:
        raise OutOfRangeError(f"day {day!r} is not valid for month {m}")

    if style == "short":
        out = to_bn_digits(str(d)) + T.DAY_SUFFIX_SHORT[d]
    elif d <= 4:
        out = T.SPOKEN_DAYS[d]
    else:
        out = T.NUMBERS[d] + T.DAY_SUFFIX_SPOKEN[d]
    out += " " + T.MONTHS[m - 1]
    if y_digits is not None:
        out += " " + (to_bn_digits(y_digits) if style == "short" else _year(y_digits, "auto"))
    return out


def currency(amount: Number, cheque: bool = False, style: str = "colloquial") -> str:
    """Taka and paisa: currency("1250.50") → এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা."""
    table, hundred = _style_tables(style)
    negative, taka, frac = _parse_number(amount)
    if negative:
        raise OutOfRangeError(f"currency amount must not be negative, got {amount!r}")
    f = (frac or "").ljust(2, "0")
    paisa = int(f[:2])
    if len(f) > 2 and f[2] >= "5":
        paisa += 1
    if paisa == 100:
        paisa = 0
        taka = _increment(taka)
    if taka != "0" or paisa == 0:
        out = _cardinal(taka, table, hundred) + " " + T.TAKA
        if paisa > 0:
            out += " " + table[paisa] + " " + T.PAISA
    else:
        out = table[paisa] + " " + T.PAISA
    if cheque:
        out += " " + T.CHEQUE_SUFFIX
    return out


def to_bn_digits(s: Union[str, int]) -> str:
    """Replace ASCII digits 0-9 with Bangla digits ০-৯; everything else is untouched."""
    return _as_text(s).translate(_EN_TO_BN)


def to_en_digits(s: Union[str, int]) -> str:
    """Replace Bangla digits ০-৯ with ASCII digits 0-9; everything else is untouched."""
    return _as_text(s).translate(_BN_TO_EN)


def _as_text(s: object) -> str:
    if isinstance(s, str):
        return s
    if isinstance(s, int) and not isinstance(s, bool):
        return str(s)
    raise InvalidInputError(f"expected str or int, got {type(s).__name__}")
