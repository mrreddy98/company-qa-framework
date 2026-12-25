import { Pressable, Text, View } from 'react-native';

import { formatCents, OrderError, orderTotal, type Line } from './orderTotal';

interface Props {
  lines: readonly Line[];
  onPay: (totalCents: number) => void;
}

/** Shows the total and a Pay button, or the reason why the order cannot be paid. */
export function OrderSummary({ lines, onPay }: Props) {
  let total: number;
  try {
    total = orderTotal(lines);
  } catch (error) {
    if (!(error instanceof OrderError)) throw error;
    return <Text role="alert">{error.message}</Text>;
  }
  return (
    <View>
      <Text>Total: {formatCents(total)}</Text>
      <Pressable role="button" onPress={() => onPay(total)}>
        <Text>Pay</Text>
      </Pressable>
    </View>
  );
}
