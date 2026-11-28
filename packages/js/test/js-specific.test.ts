import { describe, expect, it } from "vitest";
import bnspellnum, * as b from "../src/index";

describe("JS-specific behaviour", () => {
  it("accepts bigint", () => {
    expect(b.words(10n ** 21n)).toBe("এক কোটি কোটি কোটি");
    expect(b.currency(1250n)).toBe("এক হাজার দুইশো পঞ্চাশ টাকা");
  });
  it("rejects unsafe numbers and non-integers", () => {
    for (const bad of [1.5, 0.1 + 0.2, NaN, Infinity, 2 ** 53]) {
      expect(() => b.words(bad)).toThrow(b.InvalidInputError);
    }
    expect(() => b.words(true as any)).toThrow(b.InvalidInputError);
    expect(() => b.words(null as any)).toThrow(b.InvalidInputError);
  });
  it("errors carry a code and share a base class", () => {
    try {
      b.ordinal(0);
    } catch (e) {
      expect(e).toBeInstanceOf(b.BnSpellNumError);
      expect(e).toBeInstanceOf(b.OutOfRangeError);
      expect((e as b.BnSpellNumError).code).toBe("OutOfRange");
      expect((e as Error).name).toBe("OutOfRangeError");
    }
  });
  it("has a default export", () => {
    expect(bnspellnum.words(5)).toBe("পাঁচ");
  });
  it("digit helpers accept integers", () => {
    expect(b.toBnDigits(2026)).toBe("২০২৬");
  });
  it("exposes versions", () => {
    expect(b.SPEC_VERSION).toMatch(/^\d+\.\d+\.\d+/);
    expect(b.VERSION).toMatch(/^\d+\.\d+\.\d+/);
  });
});
