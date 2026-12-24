<?php

declare(strict_types=1);

namespace Orders;

final readonly class Line
{
    public function __construct(
        public int $unitPriceCents,
        public int $quantity,
    ) {
    }
}
