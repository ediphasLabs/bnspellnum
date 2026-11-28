/**
 * bnspellnum — spell out numbers in Bangla.
 * A direct port of spec/SPEC.md; keep it structurally parallel with the other ports.
 */
import * as T from "./tables";

export { SPEC_VERSION } from "./tables";
export const VERSION = "0.1.0";

export type NumberInput = number | bigint | string;
export type Style = "colloquial" | "formal";

export interface WordsOptions {
  /** `"colloquial"` (default) gives দুইশো, `"formal"` gives দুইশত. */
  style?: Style;
  /** `"formal"` (default) gives ঋণাত্মক, `"colloquial"` gives মাইনাস. */
  negativeStyle?: Style;
}
export interface OrdinalOptions {
  /** `true` gives ১ম, ২য়, ১১তম … instead of প্রথম, দ্বিতীয়, এগারোতম. */
  short?: boolean;
}
export interface YearOptions {
  /** `"auto"` (default) reads 1971 as উনিশশো একাত্তর; `"cardinal"` always uses words(). */
  mode?: "auto" | "cardinal";
}
export interface DateOptions {
  year?: NumberInput;
  /** `"spoken"` (default): আঠাশে নভেম্বর; `"short"`: ২৮শে নভেম্বর. */
  style?: "spoken" | "short";
}
export interface CurrencyOptions {
  /** Append মাত্র, as written on cheques. */
  cheque?: boolean;
  style?: Style;
}

/** Base class for every error thrown by bnspellnum. */
export class BnSpellNumError extends Error {
  readonly code: "InvalidInput" | "OutOfRange";
  constructor(code: "InvalidInput" | "OutOfRange", message: string) {
    super(message);
    this.code = code;
    this.name = new.target.name;
    Object.setPrototypeOf(this, new.target.prototype);
  }
}
/** The input is malformed (bad type, bad string, unknown option…). */
export class InvalidInputError extends BnSpellNumError {
  constructor(message: string) {
    super("InvalidInput", message);
  }
}
/** The input is well-formed but outside the allowed range. */
export class OutOfRangeError extends BnSpellNumError {
  constructor(message: string) {
    super("OutOfRange", message);
  }
}

// --------------------------------------------------------------------------- //
// Helpers
// --------------------------------------------------------------------------- //
const NUMBER_RE = /^-?[0-9]+(?:,[0-9]+)*(?:\.[0-9]+)?$/;
const WS_RE = /^[ \t\n\r\f\v]+|[ \t\n\r\f\v]+$/g;
const BN_DIGIT_RE = /[০-৯]/g;
const EN_DIGIT_RE = /[0-9]/g;

interface Parsed {
  negative: boolean;
  digits: string;
  frac: string | null;
}

function show(v: unknown): string {
  return typeof v === "string" ? JSON.stringify(v) : String(v);
}

function parseNumber(value: unknown): Parsed {
  let s: string;
  if (typeof value === "bigint") {
    s = value.toString();
  } else if (typeof value === "number") {
    if (!Number.isSafeInteger(value)) {
      throw new InvalidInputError(
        `${value} is not a safe integer; pass a string or bigint for decimals and large values`,
      );
    }
    s = value.toString();
  } else if (typeof value === "string") {
    s = toEnDigits(value.replace(WS_RE, ""));
  } else {
    throw new InvalidInputError(`unsupported input type: ${typeof value}`);
  }
  if (!NUMBER_RE.test(s)) throw new InvalidInputError(`not a valid number: ${show(value)}`);
  let negative = s.startsWith("-");
  if (negative) s = s.slice(1);
  s = s.replace(/,/g, "");
  const dot = s.indexOf(".");
  const intPart = dot < 0 ? s : s.slice(0, dot);
  const frac = dot < 0 ? null : s.slice(dot + 1);
  const digits = intPart.replace(/^0+/, "") || "0";
  if (digits === "0" && (frac === null || /^0*$/.test(frac))) negative = false;
  return { negative, digits, frac };
}

function parseInteger(value: unknown): { negative: boolean; digits: string } {
  const p = parseNumber(value);
  if (p.frac !== null) throw new InvalidInputError(`expected an integer: ${show(value)}`);
  return { negative: p.negative, digits: p.digits };
}

function smallInt(digits: string): number {
  return digits.length <= 9 ? Number(digits) : 1e9;
}

function option<A extends string>(name: string, value: unknown, allowed: readonly A[]): A {
  if (!allowed.includes(value as A)) {
    throw new InvalidInputError(`${name} must be one of ${allowed.join(", ")}, got ${show(value)}`);
  }
  return value as A;
}

function cardinal(d: string, table: readonly string[], hundred: string): string {
  if (d.length <= 2) return table[Number(d)];
  const parts: string[] = [];
  if (d.length > 7) {
    parts.push(cardinal(d.slice(0, -7), table, hundred), T.CRORE);
    d = d.slice(-7);
  }
  let r = Number(d);
  if (r >= 100000) {
    parts.push(table[Math.floor(r / 100000)], T.LAKH);
    r %= 100000;
  }
  if (r >= 1000) {
    parts.push(table[Math.floor(r / 1000)], T.THOUSAND);
    r %= 1000;
  }
  if (r >= 100) {
    parts.push(table[Math.floor(r / 100)] + hundred);
    r %= 100;
  }
  if (r > 0) parts.push(table[r]);
  return parts.join(" ");
}

function styleTables(style: unknown): [readonly string[], string] {
  return option("style", style, ["colloquial", "formal"] as const) === "formal"
    ? [T.NUMBERS_FORMAL, T.HUNDRED_FORMAL]
    : [T.NUMBERS, T.HUNDRED_COLLOQUIAL];
}

function increment(d: string): string {
  const digits = d.split("");
  for (let i = digits.length - 1; i >= 0; i--) {
    if (digits[i] === "9") {
      digits[i] = "0";
    } else {
      digits[i] = String.fromCharCode(digits[i].charCodeAt(0) + 1);
      return digits.join("");
    }
  }
  return "1" + digits.join("");
}

function yearWords(digits: string, mode: "auto" | "cardinal"): string {
  if (mode === "auto" && digits.length === 4 && digits[0] === "1" && digits[1] !== "0") {
    const hi = Number(digits.slice(0, 2));
    const lo = Number(digits.slice(2));
    const out = T.NUMBERS[hi] + T.HUNDRED_COLLOQUIAL;
    return lo > 0 ? out + " " + T.NUMBERS[lo] : out;
  }
  return cardinal(digits, T.NUMBERS, T.HUNDRED_COLLOQUIAL);
}

function asText(s: unknown): string {
  if (typeof s === "string") return s;
  if (typeof s === "bigint" || (typeof s === "number" && Number.isSafeInteger(s))) return s.toString();
  throw new InvalidInputError(`expected a string or integer, got ${typeof s}`);
}

// --------------------------------------------------------------------------- //
// Public API
// --------------------------------------------------------------------------- //

/**
 * Spell a number (integer or decimal) in Bangla words.
 * @example words(1250000) // "বারো লাখ পঞ্চাশ হাজার"
 * @example words("3.25")  // "তিন দশমিক দুই পাঁচ"
 */
export function words(n: NumberInput, options: WordsOptions = {}): string {
  const [table, hundred] = styleTables(options.style ?? "colloquial");
  const negStyle = option("negativeStyle", options.negativeStyle ?? "formal", ["formal", "colloquial"] as const);
  const { negative, digits, frac } = parseNumber(n);
  let out = cardinal(digits, table, hundred);
  if (frac !== null) {
    out += " " + T.POINT + " " + frac.split("").map((c) => table[Number(c)]).join(" ");
  }
  if (negative) {
    out = (negStyle === "formal" ? T.NEGATIVE_FORMAL : T.NEGATIVE_COLLOQUIAL) + " " + out;
  }
  return out;
}

/**
 * Ordinal form.
 * @example ordinal(1)                 // "প্রথম"
 * @example ordinal(11)                // "এগারোতম"
 * @example ordinal(2, { short: true }) // "২য়"
 */
export function ordinal(n: NumberInput, options: OrdinalOptions = {}): string {
  const { negative, digits } = parseInteger(n);
  if (negative || digits === "0") throw new OutOfRangeError(`ordinal needs n >= 1, got ${show(n)}`);
  const k = smallInt(digits);
  if (k <= 10) return (options.short ? T.ORDINALS_SHORT : T.ORDINALS)[k - 1];
  if (options.short) return toBnDigits(digits) + T.ORDINAL_SUFFIX;
  return cardinal(digits, T.NUMBERS, T.HUNDRED_COLLOQUIAL) + T.ORDINAL_SUFFIX;
}

/**
 * Read a year the way it is spoken.
 * @example year(1971) // "উনিশশো একাত্তর"
 * @example year(2026) // "দুই হাজার ছাব্বিশ"
 */
export function year(n: NumberInput, options: YearOptions = {}): string {
  const mode = option("mode", options.mode ?? "auto", ["auto", "cardinal"] as const);
  const { negative, digits } = parseInteger(n);
  if (negative) throw new OutOfRangeError(`year must not be negative, got ${show(n)}`);
  return yearWords(digits, mode);
}

/**
 * Bangla date (Gregorian day and month names).
 * @example date(28, 11)                    // "আঠাশে নভেম্বর"
 * @example date(16, 12, { year: 1971 })    // "ষোলোই ডিসেম্বর উনিশশো একাত্তর"
 * @example date(28, 11, { style: "short" }) // "২৮শে নভেম্বর"
 */
export function date(day: NumberInput, month: NumberInput, options: DateOptions = {}): string {
  const style = option("style", options.style ?? "spoken", ["spoken", "short"] as const);
  const dp = parseInteger(day);
  const mp = parseInteger(month);
  const m = mp.negative ? -1 : smallInt(mp.digits);
  if (m < 1 || m > 12) throw new OutOfRangeError(`month must be 1-12, got ${show(month)}`);
  let yDigits: string | null = null;
  if (options.year !== undefined && options.year !== null) {
    const yp = parseInteger(options.year);
    if (yp.negative || yp.digits === "0") throw new OutOfRangeError(`year must be >= 1, got ${show(options.year)}`);
    yDigits = yp.digits;
  }
  const d = dp.negative ? -1 : smallInt(dp.digits);
  let maxDay = T.MONTH_DAYS[m - 1];
  if (m === 2 && yDigits !== null) {
    const y = Number(yDigits.slice(-4));
    if (!(y % 4 === 0 && (y % 100 !== 0 || y % 400 === 0))) maxDay = 28;
  }
  if (d < 1 || d > maxDay) throw new OutOfRangeError(`day ${show(day)} is not valid for month ${m}`);

  let out: string;
  if (style === "short") out = toBnDigits(String(d)) + T.DAY_SUFFIX_SHORT[d];
  else if (d <= 4) out = T.SPOKEN_DAYS[d];
  else out = T.NUMBERS[d] + T.DAY_SUFFIX_SPOKEN[d];
  out += " " + T.MONTHS[m - 1];
  if (yDigits !== null) out += " " + (style === "short" ? toBnDigits(yDigits) : yearWords(yDigits, "auto"));
  return out;
}

/**
 * Taka and paisa. Pass amounts as strings (or bigint / integer numbers) to stay exact.
 * @example currency("1250.50") // "এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা"
 * @example currency(1250, { cheque: true }) // "এক হাজার দুইশো পঞ্চাশ টাকা মাত্র"
 */
export function currency(amount: NumberInput, options: CurrencyOptions = {}): string {
  const [table, hundred] = styleTables(options.style ?? "colloquial");
  const p = parseNumber(amount);
  if (p.negative) throw new OutOfRangeError(`currency amount must not be negative, got ${show(amount)}`);
  let taka = p.digits;
  const f = (p.frac ?? "").padEnd(2, "0");
  let paisa = Number(f.slice(0, 2));
  if (f.length > 2 && f[2] >= "5") paisa += 1;
  if (paisa === 100) {
    paisa = 0;
    taka = increment(taka);
  }
  let out: string;
  if (taka !== "0" || paisa === 0) {
    out = cardinal(taka, table, hundred) + " " + T.TAKA;
    if (paisa > 0) out += " " + table[paisa] + " " + T.PAISA;
  } else {
    out = table[paisa] + " " + T.PAISA;
  }
  if (options.cheque) out += " " + T.CHEQUE_SUFFIX;
  return out;
}

/** Replace ASCII digits 0-9 with Bangla digits ০-৯; everything else is untouched. */
export function toBnDigits(s: string | number | bigint): string {
  return asText(s).replace(EN_DIGIT_RE, (c) => T.BN_DIGITS[c.charCodeAt(0) - 48]);
}

/** Replace Bangla digits ০-৯ with ASCII digits 0-9; everything else is untouched. */
export function toEnDigits(s: string | number | bigint): string {
  return asText(s).replace(BN_DIGIT_RE, (c) => String(c.charCodeAt(0) - 0x09e6));
}

const bnspellnum = { words, ordinal, year, date, currency, toBnDigits, toEnDigits };
export default bnspellnum;
