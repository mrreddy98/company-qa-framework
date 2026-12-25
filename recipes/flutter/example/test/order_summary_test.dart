import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:orders/order_summary.dart';
import 'package:orders/order_total.dart';

void main() {
  Future<List<int>> show(WidgetTester tester, List<Line> lines) async {
    final paid = <int>[];
    final summary = OrderSummary(lines: lines, onPay: paid.add);
    await tester.pumpWidget(MaterialApp(home: Scaffold(body: summary)));
    return paid;
  }

  testWidgets('[P0] pays the discounted total', (tester) async {
    final paid = await show(tester, const [Line(10005, 1)]);

    expect(find.text('Total: 9004 cents'), findsOneWidget);
    await tester.tap(find.text('Pay'));

    expect(paid, [9004]);
  });

  testWidgets('[P1] explains a bad order and offers no Pay button', (tester) async {
    await show(tester, const []);

    expect(find.text('order has no lines'), findsOneWidget);
    expect(find.text('Pay'), findsNothing);
  });

  testWidgets('buttons are large enough, labelled and readable', (tester) async {
    final semantics = tester.ensureSemantics();
    await show(tester, const [Line(100, 1)]);

    await expectLater(tester, meetsGuideline(androidTapTargetGuideline));
    await expectLater(tester, meetsGuideline(labeledTapTargetGuideline));
    await expectLater(tester, meetsGuideline(textContrastGuideline));
    semantics.dispose();
  });
}
