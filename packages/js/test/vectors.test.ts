import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import * as b from "../src/index";

const VECTORS = join(__dirname, "..", "..", "..", "spec", "vectors");

type Case = { function?: string; input: any; options: Record<string, any>; expected?: string; error?: string };

const camel = (k: string) => k.replace(/_([a-z])/g, (_, c) => c.toUpperCase());
const opts = (o: Record<string, any>) => Object.fromEntries(Object.entries(o).map(([k, v]) => [camel(k), v]));

function call(fn: string, input: any, o: Record<string, any>): string {
  switch (fn) {
    case "words": return b.words(input, opts(o));
    case "ordinal": return b.ordinal(input, opts(o));
    case "year": return b.year(input, opts(o));
    case "date": return b.date(input[0], input[1], { ...opts(o), year: input[2] });
    case "currency": return b.currency(input, opts(o));
    case "to_bn_digits": return b.toBnDigits(input);
    case "to_en_digits": return b.toEnDigits(input);
  }
  throw new Error(`unknown function ${fn}`);
}

const ERRORS: Record<string, any> = { InvalidInput: b.InvalidInputError, OutOfRange: b.OutOfRangeError };
let total = 0;

for (const file of readdirSync(VECTORS).filter((f) => f.endsWith(".json")).sort()) {
  const data = JSON.parse(readFileSync(join(VECTORS, file), "utf8"));
  describe(file, () => {
    data.cases.forEach((c: Case, i: number) => {
      total++;
      const fn = c.function ?? data.function;
      it(`[${i}] ${fn}(${JSON.stringify(c.input)}, ${JSON.stringify(c.options)})`, () => {
        if (c.error) {
          expect(() => call(fn, c.input, c.options)).toThrow(ERRORS[c.error]);
        } else {
          expect(call(fn, c.input, c.options)).toBe(c.expected);
        }
      });
    });
  });
}

describe("suite", () => {
  it("found the shared vectors", () => expect(total).toBeGreaterThan(500));
});
