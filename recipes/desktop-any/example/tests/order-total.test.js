import assert from 'node:assert/strict';
import { test } from 'node:test';

import { OrderError, orderTotal } from '../src/order-total.js';

/** @param {[price: number, quantity: number][]} lines */
const total = (...lines) =>
  orderTotal(lines.map(([unitPriceCents, quantity]) => ({ unitPriceCents, quantity })));

test('[P0] adds up lines', () => assert.equal(total([1_999, 2], [500, 1]), 4_498));
test('[P0] just below discount', () => assert.equal(total([9_999, 1]), 9_999));
test('[P0] exactly at discount', () => assert.equal(total([10_000, 1]), 9_000));
// 10% of 10,005 is 1,000.5: half up takes off 1,001, so 9,004 is left.
test('[P0] half cent rounds up', () => assert.equal(total([10_005, 1]), 9_004));
test('below half rounds down', () => assert.equal(total([10_004, 1]), 9_004));
test('free item', () => assert.equal(total([0, 1]), 0));
test('largest quantity', () => assert.equal(total([1, 999]), 999));
test('largest price', () => assert.equal(total([10_000_000, 1]), 9_000_000));

/** @param {() => number} act @param {RegExp} message */
const rejects = (act, message) =>
  assert.throws(act, (error) => error instanceof OrderError && message.test(error.message));

test('[P1] empty order', () => rejects(() => total(), /no lines/));
test('[P1] quantity zero', () => rejects(() => total([100, 0]), /quantity/));
test('[P1] price negative', () => rejects(() => total([-1, 1]), /unit price/));
test('quantity negative', () => rejects(() => total([100, -1]), /quantity/));
test('quantity too large', () => rejects(() => total([100, 1_000]), /quantity/));
test('price too large', () => rejects(() => total([10_000_001, 1]), /unit price/));
test('fractional cents', () => rejects(() => total([10.5, 1]), /unit price/));
test('second line is bad', () => rejects(() => total([100, 1], [100, 0]), /quantity/));
