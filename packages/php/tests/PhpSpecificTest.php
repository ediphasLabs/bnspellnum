<?php

declare(strict_types=1);

namespace Ediphas\BnSpellNum\Tests;

use Ediphas\BnSpellNum\BnSpellNum as B;
use Ediphas\BnSpellNum\BnSpellNumException;
use Ediphas\BnSpellNum\InvalidInputException;
use PHPUnit\Framework\TestCase;

final class PhpSpecificTest extends TestCase
{
    public function testIntMinAndMax(): void
    {
        self::assertStringStartsWith('ঋণাত্মক ', B::words(PHP_INT_MIN));
        self::assertSame(B::words((string) PHP_INT_MAX), B::words(PHP_INT_MAX));
    }

    public function testFloatsAreRejected(): void
    {
        foreach ([fn () => B::currency(1.5), fn () => B::words(3.0), fn () => B::date(1.0, 1)] as $f) {
            try {
                $f();
                self::fail('expected InvalidInputException');
            } catch (InvalidInputException) {
                $this->addToAssertionCount(1);
            }
        }
    }

    public function testExceptionHierarchy(): void
    {
        try {
            B::words('abc');
            self::fail('expected exception');
        } catch (InvalidInputException $e) {
            self::assertInstanceOf(BnSpellNumException::class, $e);
            self::assertInstanceOf(\InvalidArgumentException::class, $e);
        }
    }

    public function testVersions(): void
    {
        self::assertMatchesRegularExpression('/^\d+\.\d+\.\d+/', B::SPEC_VERSION);
    }
}
