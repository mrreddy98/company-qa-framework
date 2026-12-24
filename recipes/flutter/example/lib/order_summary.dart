import 'package:material_ui/material_ui.dart';

import 'order_total.dart';

/// Shows the total and a Pay button, or the reason why the order cannot be paid.
class OrderSummary extends StatelessWidget {
  const OrderSummary({super.key, required this.lines, required this.onPay});

  final List<Line> lines;
  final ValueChanged<int> onPay;

  @override
  Widget build(BuildContext context) {
    final int total;
    try {
      total = orderTotal(lines);
    } on OrderException catch (error) {
      return Text(error.message);
    }
    return Column(
      children: [
        Text('Total: $total cents'),
        FilledButton(onPressed: () => onPay(total), child: const Text('Pay')),
      ],
    );
  }
}
