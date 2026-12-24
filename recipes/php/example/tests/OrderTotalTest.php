<?php

declare(strict_types=1);

namespace Orders\Tests;

use Orders\Line;
use Orders\OrderException;
use Orders\OrderTotal;
use PHPUnit\Framework\Attributes\CoversClass;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

#[CoversClass(OrderTotal::class)]
#[CoversClass(Line::class)]
final class OrderTotalTest extends TestCase
{
    /** @param list<Line> $lines */
    #[DataProvider('totals')]
    public function testTotal(array $lines, int $expectedCents): void
    {
        self::assertSame($expectedCents, OrderTotal::of($lines));
    }

    /** @return iterable<string, array{list<Line>, int}> */
    public static function totals(): iterable
    {
        yield '[P0] adds up lines' => [[new Line(1_999, 2), new Line(500, 1)], 4_498];
        yield '[P0] just below discount' => [[new Line(9_999, 1)], 9_999];
        yield '[P0] exactly at discount' => [[new Line(10_000, 1)], 9_000];
        // 10% of 10,005 is 1,000.5: half up takes off 1,001, so 9,004 is left.
        yield '[P0] half cent rounds up' => [[new Line(10_005, 1)], 9_004];
        yield 'below half rounds down' => [[new Line(10_004, 1)], 9_004];
        yield 'free item' => [[new Line(0, 1)], 0];
        yield 'largest quantity' => [[new Line(1, 999)], 999];
        yield 'largest price' => [[new Line(10_000_000, 1)], 9_000_000];
    }

    /** @param list<Line> $lines */
    #[DataProvider('badOrders')]
    public function testRejects(array $lines, string $message): void
    {
        $this->expectException(OrderException::class);
        $this->expectExceptionMessage($message);

        OrderTotal::of($lines);
    }

    /** @return iterable<string, array{list<Line>, string}> */
    public static function badOrders(): iterable
    {
        yield '[P1] empty order' => [[], 'no lines'];
        yield '[P1] quantity zero' => [[new Line(100, 0)], 'quantity'];
        yield '[P1] price negative' => [[new Line(-1, 1)], 'unit price'];
        yield 'quantity negative' => [[new Line(100, -1)], 'quantity'];
        yield 'quantity too large' => [[new Line(100, 1_000)], 'quantity'];
        yield 'price too large' => [[new Line(10_000_001, 1)], 'unit price'];
        yield 'second line is bad' => [[new Line(100, 1), new Line(100, 0)], 'quantity'];
    }
}
