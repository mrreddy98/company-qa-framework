import { fireEvent, render, screen } from '@testing-library/react-native';

import { OrderSummary } from './OrderSummary';

test('[P0] shows the discounted total and pays that amount', async () => {
  const onPay = jest.fn();
  await render(<OrderSummary lines={[{ unitPriceCents: 10_005, quantity: 1 }]} onPay={onPay} />);

  expect(screen.getByText('Total: 90.04')).toBeOnTheScreen();
  await fireEvent.press(screen.getByRole('button', { name: 'Pay' }));

  expect(onPay).toHaveBeenCalledTimes(1);
  expect(onPay).toHaveBeenCalledWith(9_004);
});

test('[P1] an order that breaks a rule shows the reason and no Pay button', async () => {
  await render(<OrderSummary lines={[]} onPay={jest.fn()} />);

  expect(screen.getByRole('alert')).toHaveTextContent('order has no lines');
  expect(screen.queryByRole('button', { name: 'Pay' })).toBeNull();
});
