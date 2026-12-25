import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { delay, http, HttpResponse } from "msw";
import { beforeEach, expect, test } from "vitest";
import { OrderForm } from "./OrderForm";
import { server } from "./test-setup";

let requests: unknown[];

beforeEach(() => {
  requests = [];
  server.use(
    http.post("/api/orders", async ({ request }) => {
      requests.push(await request.json());
      await delay(20);
      return HttpResponse.json({ id: "A-1" }, { status: 201 });
    }),
  );
});

async function order(quantity: string) {
  const user = userEvent.setup();
  render(<OrderForm />);
  await user.clear(screen.getByLabelText("Quantity"));
  if (quantity) await user.type(screen.getByLabelText("Quantity"), quantity);
  await user.click(screen.getByRole("button", { name: "Place order" }));
  return user;
}

test("[P0] places an order and shows its number", async () => {
  await order("3");
  expect(await screen.findByText("Order A-1 placed")).toBeInTheDocument();
  expect(requests).toEqual([{ quantity: 3 }]);
});

test("[P0] an invalid quantity is explained and never sent", async () => {
  await order("100");
  expect(screen.getByLabelText("Quantity")).toBeInvalid();
  expect(screen.getByLabelText("Quantity")).toHaveAccessibleDescription(
    "Enter a number from 1 to 99",
  );
  expect(requests).toEqual([]);
});

test("[P1] a second click while saving does not order twice", async () => {
  const user = await order("1");
  const button = screen.getByRole("button", { name: "Placing order..." });
  expect(button).toBeDisabled();
  await user.click(button);
  await screen.findByText("Order A-1 placed");
  expect(requests).toHaveLength(1);
});

test.each([
  {
    name: "the server fails",
    reply: () => HttpResponse.json({ error: "internal_error" }, { status: 500 }),
  },
  { name: "the network is down", reply: () => HttpResponse.error() },
  { name: "the reply is not JSON", reply: () => new HttpResponse("<html>", { status: 200 }) },
])("[P0] when $name the user sees an error and can retry", async ({ reply }) => {
  server.use(http.post("/api/orders", reply, { once: true }));
  const user = await order("2");
  expect(await screen.findByRole("alert")).toHaveTextContent("Your order was not placed");

  await user.click(screen.getByRole("button", { name: "Place order" }));
  expect(await screen.findByText("Order A-1 placed")).toBeInTheDocument();
  expect(screen.queryByRole("alert")).not.toBeInTheDocument();
});
