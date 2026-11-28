"""Python-only behaviour that the shared vectors cannot express."""
from decimal import Decimal

import pytest

import bnspellnum as b


def test_decimal_inputs_are_exact():
    assert b.currency(Decimal("1250.50")) == "এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা"
    assert b.words(Decimal("3.25")) == "তিন দশমিক দুই পাঁচ"
    assert b.words(Decimal("1E+3")) == "এক হাজার"


@pytest.mark.parametrize("bad", [1.5, 3.0, True, None, [1], Decimal("NaN"), Decimal("Infinity")])
def test_rejected_types(bad):
    with pytest.raises(b.InvalidInputError):
        b.words(bad)


def test_float_currency_rejected():
    with pytest.raises(b.InvalidInputError):
        b.currency(0.1 + 0.2)


def test_huge_python_int():
    assert b.words(10**21) == "এক কোটি কোটি কোটি"


def test_errors_share_a_base_and_are_value_errors():
    for exc in (b.InvalidInputError, b.OutOfRangeError):
        assert issubclass(exc, b.BnSpellNumError)
        assert issubclass(exc, ValueError)


def test_digits_accept_int():
    assert b.to_bn_digits(2026) == "২০২৬"


def test_keyword_year_in_date():
    assert b.date(16, 12, year=1971) == "ষোলোই ডিসেম্বর উনিশশো একাত্তর"


def test_version():
    assert b.SPEC_VERSION
    assert b.__version__
