# frozen_string_literal: true

RSpec.describe OrderTotal do
  def total(*lines)
    described_class.call(lines.map { |price, quantity| described_class::Line.new(price, quantity) })
  end

  {
    "[P0] adds up lines" => [[[1_999, 2], [500, 1]], 4_498],
    "[P0] charges full price just below the discount" => [[[9_999, 1]], 9_999],
    "[P0] discounts exactly at the threshold" => [[[10_000, 1]], 9_000],
    # 10% of 10,005 is 1,000.5: half up takes off 1,001, so 9,004 is left.
    "[P0] rounds half a cent up" => [[[10_005, 1]], 9_004],
    "rounds below half down" => [[[10_004, 1]], 9_004],
    "allows a free item" => [[[0, 1]], 0],
    "allows the largest quantity" => [[[1, 999]], 999],
    "allows the largest price" => [[[10_000_000, 1]], 9_000_000]
  }.each do |name, (lines, expected)|
    it(name) { expect(total(*lines)).to eq(expected) }
  end

  {
    "[P1] rejects an empty order" => [[], "no lines"],
    "[P1] rejects quantity zero" => [[[100, 0]], "quantity"],
    "[P1] rejects a negative price" => [[[-1, 1]], "unit price"],
    "rejects a negative quantity" => [[[100, -1]], "quantity"],
    "rejects a quantity that is too large" => [[[100, 1_000]], "quantity"],
    "rejects a price that is too large" => [[[10_000_001, 1]], "unit price"],
    "rejects a bad second line" => [[[100, 1], [100, 0]], "quantity"],
    "rejects fractional cents" => [[[10.5, 1]], "whole numbers"]
  }.each do |name, (lines, message)|
    it(name) { expect { total(*lines) }.to raise_error(described_class::OrderError, /#{message}/) }
  end
end
