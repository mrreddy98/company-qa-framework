import { OrderError, orderTotal } from './order-total.js';

const form = /** @type {HTMLFormElement} */ (document.querySelector('form'));
const status = /** @type {HTMLElement} */ (document.querySelector('[role=status]'));

form.addEventListener('submit', (event) => {
  event.preventDefault();
  const data = new FormData(form);
  const line = { unitPriceCents: Number(data.get('price')), quantity: Number(data.get('quantity')) };
  try {
    status.textContent = `Total: ${orderTotal([line])} cents`;
  } catch (error) {
    if (!(error instanceof OrderError)) throw error;
    status.textContent = `Error: ${error.message}`;
  }
});
