<?php

declare(strict_types=1);

namespace Ediphas\BnSpellNum;

/**
 * Spell out numbers in Bangla.
 *
 * A direct port of spec/SPEC.md; keep it structurally parallel with the other ports.
 * All arithmetic is done on digit strings, so arbitrarily large integers work
 * without bcmath or gmp.
 */
final class BnSpellNum
{
    public const VERSION = '0.1.0';
    public const SPEC_VERSION = Tables::SPEC_VERSION;

    private const NUMBER_RE = '/^-?[0-9]+(?:,[0-9]+)*(?:\.[0-9]+)?$/D';
    private const WS = " \t\n\r\f\v";

    private function __construct()
    {
    }

    /**
     * Spell a number (integer or decimal) in Bangla words.
     *
     * Floats are accepted by the signature only so they can be rejected with
     * InvalidInputException even without strict_types; pass decimals as strings.
     *
     * @param int|string|float $n     integer, or a numeric string (ASCII or Bangla digits)
     * @param string     $style       'colloquial' (দুইশো) or 'formal' (দুইশত)
     * @param string     $negativeStyle 'formal' (ঋণাত্মক) or 'colloquial' (মাইনাস)
     */
    public static function words(int|string|float $n, string $style = 'colloquial', string $negativeStyle = 'formal'): string
    {
        [$table, $hundred] = self::styleTables($style);
        self::option('negativeStyle', $negativeStyle, ['formal', 'colloquial']);
        [$negative, $digits, $frac] = self::parseNumber($n);
        $out = self::cardinal($digits, $table, $hundred);
        if ($frac !== null) {
            $fracWords = array_map(static fn (string $c): string => $table[(int) $c], str_split($frac));
            $out .= ' ' . Tables::POINT . ' ' . implode(' ', $fracWords);
        }
        if ($negative) {
            $out = ($negativeStyle === 'formal' ? Tables::NEGATIVE_FORMAL : Tables::NEGATIVE_COLLOQUIAL) . ' ' . $out;
        }
        return $out;
    }

    /** Ordinal form: প্রথম, দ্বিতীয় ... এগারোতম; with $short: ১ম, ২য় ... ১১তম. */
    public static function ordinal(int|string|float $n, bool $short = false): string
    {
        [$negative, $digits] = self::parseInteger($n);
        if ($negative || $digits === '0') {
            throw new OutOfRangeException('ordinal needs n >= 1, got ' . var_export($n, true));
        }
        $k = self::smallInt($digits);
        if ($k <= 10) {
            return ($short ? Tables::ORDINALS_SHORT : Tables::ORDINALS)[$k - 1];
        }
        if ($short) {
            return self::toBnDigits($digits) . Tables::ORDINAL_SUFFIX;
        }
        return self::cardinal($digits, Tables::NUMBERS, Tables::HUNDRED_COLLOQUIAL) . Tables::ORDINAL_SUFFIX;
    }

    /** Read a year the way it is spoken: 1971 → উনিশশো একাত্তর. $mode is 'auto' or 'cardinal'. */
    public static function year(int|string|float $n, string $mode = 'auto'): string
    {
        self::option('mode', $mode, ['auto', 'cardinal']);
        [$negative, $digits] = self::parseInteger($n);
        if ($negative) {
            throw new OutOfRangeException('year must not be negative, got ' . var_export($n, true));
        }
        return self::yearWords($digits, $mode);
    }

    /** Bangla date: date(28, 11) → আঠাশে নভেম্বর. $style is 'spoken' or 'short' (২৮শে নভেম্বর). */
    public static function date(int|string|float $day, int|string|float $month, int|string|float|null $year = null, string $style = 'spoken'): string
    {
        self::option('style', $style, ['spoken', 'short']);
        [$dNeg, $dDigits] = self::parseInteger($day);
        [$mNeg, $mDigits] = self::parseInteger($month);
        $m = $mNeg ? -1 : self::smallInt($mDigits);
        if ($m < 1 || $m > 12) {
            throw new OutOfRangeException('month must be 1-12, got ' . var_export($month, true));
        }
        $yDigits = null;
        if ($year !== null) {
            [$yNeg, $yDigits] = self::parseInteger($year);
            if ($yNeg || $yDigits === '0') {
                throw new OutOfRangeException('year must be >= 1, got ' . var_export($year, true));
            }
        }
        $d = $dNeg ? -1 : self::smallInt($dDigits);
        $maxDay = Tables::MONTH_DAYS[$m - 1];
        if ($m === 2 && $yDigits !== null) {
            $y = (int) substr($yDigits, -4);
            if (!($y % 4 === 0 && ($y % 100 !== 0 || $y % 400 === 0))) {
                $maxDay = 28;
            }
        }
        if ($d < 1 || $d > $maxDay) {
            throw new OutOfRangeException('day ' . var_export($day, true) . " is not valid for month $m");
        }

        if ($style === 'short') {
            $out = self::toBnDigits((string) $d) . Tables::DAY_SUFFIX_SHORT[$d];
        } elseif ($d <= 4) {
            $out = Tables::SPOKEN_DAYS[$d];
        } else {
            $out = Tables::NUMBERS[$d] . Tables::DAY_SUFFIX_SPOKEN[$d];
        }
        $out .= ' ' . Tables::MONTHS[$m - 1];
        if ($yDigits !== null) {
            $out .= ' ' . ($style === 'short' ? self::toBnDigits($yDigits) : self::yearWords($yDigits, 'auto'));
        }
        return $out;
    }

    /**
     * Taka and paisa: currency('1250.50') → এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা.
     * Pass amounts as strings; floats throw InvalidInputException because they are not exact.
     */
    public static function currency(int|string|float $amount, bool $cheque = false, string $style = 'colloquial'): string
    {
        [$table, $hundred] = self::styleTables($style);
        [$negative, $taka, $frac] = self::parseNumber($amount);
        if ($negative) {
            throw new OutOfRangeException('currency amount must not be negative, got ' . var_export($amount, true));
        }
        $f = str_pad($frac ?? '', 2, '0');
        $paisa = (int) substr($f, 0, 2);
        if (strlen($f) > 2 && $f[2] >= '5') {
            $paisa++;
        }
        if ($paisa === 100) {
            $paisa = 0;
            $taka = self::increment($taka);
        }
        if ($taka !== '0' || $paisa === 0) {
            $out = self::cardinal($taka, $table, $hundred) . ' ' . Tables::TAKA;
            if ($paisa > 0) {
                $out .= ' ' . $table[$paisa] . ' ' . Tables::PAISA;
            }
        } else {
            $out = $table[$paisa] . ' ' . Tables::PAISA;
        }
        if ($cheque) {
            $out .= ' ' . Tables::CHEQUE_SUFFIX;
        }
        return $out;
    }

    /** Replace ASCII digits 0-9 with Bangla digits ০-৯; everything else is untouched. */
    public static function toBnDigits(int|string $s): string
    {
        return strtr((string) $s, array_combine(range('0', '9'), Tables::BN_DIGITS));
    }

    /** Replace Bangla digits ০-৯ with ASCII digits 0-9; everything else is untouched. */
    public static function toEnDigits(int|string $s): string
    {
        return strtr((string) $s, array_combine(Tables::BN_DIGITS, range('0', '9')));
    }

    // ------------------------------------------------------------------ //
    // Helpers
    // ------------------------------------------------------------------ //

    /** @return array{0: bool, 1: string, 2: ?string} */
    private static function parseNumber(mixed $value): array
    {
        if (is_int($value)) {
            $s = (string) $value;
        } elseif (is_float($value)) {
            throw new InvalidInputException('floats are not accepted; pass a numeric string for exact values');
        } elseif (is_string($value)) {
            $s = self::toEnDigits(trim($value, self::WS));
        } else {
            throw new InvalidInputException('unsupported input type: ' . get_debug_type($value));
        }
        if (preg_match(self::NUMBER_RE, $s) !== 1) {
            throw new InvalidInputException('not a valid number: ' . var_export($value, true));
        }
        $negative = $s[0] === '-';
        if ($negative) {
            $s = substr($s, 1);
        }
        $s = str_replace(',', '', $s);
        $dot = strpos($s, '.');
        $intPart = $dot === false ? $s : substr($s, 0, $dot);
        $frac = $dot === false ? null : substr($s, $dot + 1);
        $digits = ltrim($intPart, '0');
        if ($digits === '') {
            $digits = '0';
        }
        if ($digits === '0' && ($frac === null || trim($frac, '0') === '')) {
            $negative = false;
        }
        return [$negative, $digits, $frac];
    }

    /** @return array{0: bool, 1: string} */
    private static function parseInteger(mixed $value): array
    {
        [$negative, $digits, $frac] = self::parseNumber($value);
        if ($frac !== null) {
            throw new InvalidInputException('expected an integer: ' . var_export($value, true));
        }
        return [$negative, $digits];
    }

    private static function smallInt(string $digits): int
    {
        return strlen($digits) <= 9 ? (int) $digits : 1000000000;
    }

    /** @param list<string> $allowed */
    private static function option(string $name, string $value, array $allowed): void
    {
        if (!in_array($value, $allowed, true)) {
            throw new InvalidInputException("$name must be one of " . implode(', ', $allowed) . ", got '$value'");
        }
    }

    /** @param list<string> $table */
    private static function cardinal(string $d, array $table, string $hundred): string
    {
        if (strlen($d) <= 2) {
            return $table[(int) $d];
        }
        $parts = [];
        if (strlen($d) > 7) {
            $parts[] = self::cardinal(substr($d, 0, -7), $table, $hundred);
            $parts[] = Tables::CRORE;
            $d = substr($d, -7);
        }
        $r = (int) $d;
        if ($r >= 100000) {
            $parts[] = $table[intdiv($r, 100000)];
            $parts[] = Tables::LAKH;
            $r %= 100000;
        }
        if ($r >= 1000) {
            $parts[] = $table[intdiv($r, 1000)];
            $parts[] = Tables::THOUSAND;
            $r %= 1000;
        }
        if ($r >= 100) {
            $parts[] = $table[intdiv($r, 100)] . $hundred;
            $r %= 100;
        }
        if ($r > 0) {
            $parts[] = $table[$r];
        }
        return implode(' ', $parts);
    }

    /** @return array{0: list<string>, 1: string} */
    private static function styleTables(string $style): array
    {
        self::option('style', $style, ['colloquial', 'formal']);
        return $style === 'formal'
            ? [Tables::NUMBERS_FORMAL, Tables::HUNDRED_FORMAL]
            : [Tables::NUMBERS, Tables::HUNDRED_COLLOQUIAL];
    }

    private static function increment(string $d): string
    {
        for ($i = strlen($d) - 1; $i >= 0; $i--) {
            if ($d[$i] === '9') {
                $d[$i] = '0';
            } else {
                $d[$i] = chr(ord($d[$i]) + 1);
                return $d;
            }
        }
        return '1' . $d;
    }

    private static function yearWords(string $digits, string $mode): string
    {
        if ($mode === 'auto' && strlen($digits) === 4 && $digits[0] === '1' && $digits[1] !== '0') {
            $hi = (int) substr($digits, 0, 2);
            $lo = (int) substr($digits, 2);
            $out = Tables::NUMBERS[$hi] . Tables::HUNDRED_COLLOQUIAL;
            return $lo > 0 ? $out . ' ' . Tables::NUMBERS[$lo] : $out;
        }
        return self::cardinal($digits, Tables::NUMBERS, Tables::HUNDRED_COLLOQUIAL);
    }
}
