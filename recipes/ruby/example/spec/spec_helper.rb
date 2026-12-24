# frozen_string_literal: true

# SimpleCov must start before the code under test is loaded.
require "simplecov"
require "simplecov-cobertura"
SimpleCov.start do
  coverage_dir "reports/coverage"
  skip "/spec/"
  formatter SimpleCov::Formatter::CoberturaFormatter
end

require "order_total"
