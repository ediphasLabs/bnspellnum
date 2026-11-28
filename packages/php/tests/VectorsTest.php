<?php

declare(strict_types=1);

namespace Ediphas\BnSpellNum\Tests;

use Ediphas\BnSpellNum\BnSpellNum as B;
use Ediphas\BnSpellNum\InvalidInputException;
use Ediphas\BnSpellNum\OutOfRangeException;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

/** Runs every shared conformance vector in spec/vectors. */
final class VectorsTest extends TestCase
{
    /**
     * The vectors live in the monorepo; BNSPELLNUM_VECTORS overrides the path
     * (used when testing the split package).
     */
    private static function vectorDir(): string
    {
        return getenv('BNSPELLNUM_VECTORS') ?: dirname(__DIR__, 3) . '/spec/vectors';
    }

    /** @return iterable<string, array{string, array<string, mixed>}> */
    public static function cases(): iterable
    {
        $files = glob(self::vectorDir() . '/*.json');
        sort($files);
        foreach ($files as $file) {
            $data = json_decode((string) file_get_contents($file), true, 512, JSON_THROW_ON_ERROR);
            foreach ($data['cases'] as $i => $case) {
                $fn = $case['function'] ?? $data['function'];
                yield basename($file, '.json') . "[$i] $fn" => [$fn, $case];
            }
        }
    }

    /** @param array<string, mixed> $o */
    private static function call(string $fn, mixed $in, array $o): string
    {
        return match ($fn) {
            'words' => B::words($in, $o['style'] ?? 'colloquial', $o['negative_style'] ?? 'formal'),
            'ordinal' => B::ordinal($in, $o['short'] ?? false),
            'year' => B::year($in, $o['mode'] ?? 'auto'),
            'date' => B::date($in[0], $in[1], $in[2] ?? null, $o['style'] ?? 'spoken'),
            'currency' => B::currency($in, $o['cheque'] ?? false, $o['style'] ?? 'colloquial'),
            'to_bn_digits' => B::toBnDigits($in),
            'to_en_digits' => B::toEnDigits($in),
        };
    }

    /** @param array<string, mixed> $case */
    #[DataProvider('cases')]
    public function testVector(string $fn, array $case): void
    {
        if (isset($case['error'])) {
            $this->expectException($case['error'] === 'OutOfRange' ? OutOfRangeException::class : InvalidInputException::class);
            self::call($fn, $case['input'], $case['options']);
            return;
        }
        self::assertSame($case['expected'], self::call($fn, $case['input'], $case['options']));
    }

    public function testVectorsFound(): void
    {
        self::assertGreaterThan(500, iterator_count(self::cases()));
    }
}
