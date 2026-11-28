"""Run every shared conformance vector in spec/vectors against the Python port."""
import json
from pathlib import Path

import pytest

import bnspellnum as b

VECTORS = Path(__file__).resolve().parents[3] / "spec" / "vectors"
ERRORS = {"InvalidInput": b.InvalidInputError, "OutOfRange": b.OutOfRangeError}


def _cases():
    for path in sorted(VECTORS.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for i, case in enumerate(data["cases"]):
            fn = case.get("function", data["function"])
            yield pytest.param(fn, case, id=f"{path.stem}[{i}]-{fn}({case['input']!r})")


def call(fn, inp, opt):
    if fn == "words":
        return b.words(inp, **opt)
    if fn == "ordinal":
        return b.ordinal(inp, **opt)
    if fn == "year":
        return b.year(inp, **opt)
    if fn == "date":
        return b.date(*inp, **opt)
    if fn == "currency":
        return b.currency(inp, **opt)
    if fn == "to_bn_digits":
        return b.to_bn_digits(inp)
    if fn == "to_en_digits":
        return b.to_en_digits(inp)
    raise AssertionError(f"unknown function {fn}")


@pytest.mark.parametrize("fn,case", list(_cases()))
def test_vector(fn, case):
    if "error" in case:
        with pytest.raises(ERRORS[case["error"]]):
            call(fn, case["input"], case["options"])
    else:
        assert call(fn, case["input"], case["options"]) == case["expected"]


def test_vectors_found():
    assert len(list(_cases())) > 500
