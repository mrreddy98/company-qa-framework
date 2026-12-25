import { formatCents, OrderError, orderTotal, type Line } from './orderTotal';

const line = (unitPriceCents: number, quantity: number): Line => ({ unitPriceCents, quantity });

describe('orderTotal', () => {
  test.each<[string, Line[], number]>([
    ['[P0] adds up lines', [line(1_999, 2), line(500, 1)], 4_498],
    ['[P0] just below discount', [line(9_999, 1)], 9_999],
    ['[P0] exactly at discount', [line(10_000, 1)], 9_000],
    // 10% of 10,005 is 1,000.5: half up takes off 1,001, so 9,004 is left.
    ['[P0] half cent rounds up', [line(10_005, 1)], 9_004],
    ['below half rounds down', [line(10_004, 1)], 9_004],
    ['free item', [line(0, 1)], 0],
    ['largest quantity', [line(1, 999)], 999],
    ['largest price', [line(10_000_000, 1)], 9_000_000],
  ])('%s', (_name, lines, expected) => {
    expect(orderTotal(lines)).toBe(expected);
  });

  test.each<[string, Line[], string]>([
    ['[P1] empty order', [], 'no lines'],
    ['[P1] quantity zero', [line(100, 0)], 'quantity'],
    ['[P1] price negative', [line(-1, 1)], 'unit price'],
    ['quantity negative', [line(100, -1)], 'quantity'],
    ['quantity too large', [line(100, 1_000)], 'quantity'],
    ['price too large', [line(10_000_001, 1)], 'unit price'],
    ['second line is bad', [line(100, 1), line(100, 0)], 'quantity'],
    ['fractional cents', [line(10.5, 1)], 'unit price'],
    ['price is not a number', [line(NaN, 1)], 'unit price'],
  ])('%s', (_name, lines, message) => {
    const act = () => orderTotal(lines);
    expect(act).toThrow(OrderError);
    expect(act).toThrow(message);
  });
});

test.each([
  [0, '0.00'],
  [5, '0.05'],
  [9_004, '90.04'],
])('formatCents(%i) is %s', (cents, expected) => {
  expect(formatCents(cents)).toBe(expected);
});
