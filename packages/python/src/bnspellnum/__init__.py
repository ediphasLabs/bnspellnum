"""Spell out numbers in Bangla.

>>> import bnspellnum
>>> bnspellnum.words(1250000)
'বারো লাখ পঞ্চাশ হাজার'
>>> bnspellnum.currency("1250.50")
'এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা'
>>> bnspellnum.year(1971)
'উনিশশো একাত্তর'
>>> bnspellnum.date(28, 11)
'আঠাশে নভেম্বর'
>>> bnspellnum.to_bn_digits("2026")
'২০২৬'
"""
from ._core import (
    BnSpellNumError,
    InvalidInputError,
    OutOfRangeError,
    currency,
    date,
    ordinal,
    to_bn_digits,
    to_en_digits,
    words,
    year,
)
from ._tables import SPEC_VERSION

__version__ = "0.1.0"

__all__ = [
    "BnSpellNumError", "InvalidInputError", "OutOfRangeError", "SPEC_VERSION", "__version__",
    "currency", "date", "ordinal", "to_bn_digits", "to_en_digits", "words", "year",
]
