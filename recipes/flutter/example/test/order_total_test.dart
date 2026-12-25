import 'package:flutter_test/flutter_test.dart';
import 'package:orders/order_total.dart';

void main() {
  void total(String name, List<Line> lines, int expectedCents) =>
      test(name, () => expect(orderTotal(lines), expectedCents));

  total('[P0] adds up lines', const [Line(1999, 2), Line(500, 1)], 4498);
  total('[P0] just below discount', const [Line(9999, 1)], 9999);
  total('[P0] exactly at discount', const [Line(10000, 1)], 9000);
  // 10% of 10,005 is 1,000.5: half up takes off 1,001, so 9,004 is left.
  total('[P0] half cent rounds up', const [Line(10005, 1)], 9004);
  total('below half rounds down', const [Line(10004, 1)], 9004);
  total('free item', const [Line(0, 1)], 0);
  total('largest quantity', const [Line(1, 999)], 999);
  total('largest price', const [Line(10000000, 1)], 9000000);

  void rejects(String name, List<Line> lines, String reason) => test(
    name,
    () => expect(
      () => orderTotal(lines),
      throwsA(isA<OrderException>().having((e) => e.message, 'message', contains(reason))),
    ),
  );

  rejects('[P1] empty order', const [], 'no lines');
  rejects('[P1] quantity zero', const [Line(100, 0)], 'quantity');
  rejects('[P1] price negative', const [Line(-1, 1)], 'unit price');
  rejects('quantity negative', const [Line(100, -1)], 'quantity');
  rejects('quantity too large', const [Line(100, 1000)], 'quantity');
  rejects('price too large', const [Line(10000001, 1)], 'unit price');
  rejects('second line is bad', const [Line(100, 1), Line(100, 0)], 'quantity');
}
