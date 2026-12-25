import { DatabaseSync } from "node:sqlite";
import request from "supertest";
import { afterEach, beforeEach, expect, test } from "vitest";
import { createApp } from "../../src/app.ts";
import { OrderStore } from "../../src/orders.ts";

let db: DatabaseSync;
let app: ReturnType<typeof createApp>;
let available: boolean;

// A real, empty database for every test, so tests cannot affect each other.
beforeEach(() => {
  db = new DatabaseSync(":memory:");
  available = true;
  app = createApp(new OrderStore(db), async () => available);
});
afterEach(() => db.close());

const orderCount = () => db.prepare("SELECT count(*) AS n FROM orders").get()?.n;

test("[P0] a created order can be read back", async () => {
  const created = await request(app).post("/orders").send({ item: "Pen", quantity: 10 });
  expect(created.status).toBe(201);
  expect(created.body).toEqual({ id: 1, item: "Pen", quantity: 10, totalCents: 2250 });

  const found = await request(app).get(created.headers.location!);
  expect(found.status).toBe(200);
  expect(found.body).toEqual(created.body);
});

test.each([
  { name: "quantity 0", body: { item: "Pen", quantity: 0 }, fields: ["quantity"] },
  { name: "quantity 100", body: { item: "Pen", quantity: 100 }, fields: ["quantity"] },
  { name: "text quantity", body: { item: "Pen", quantity: "1" }, fields: ["quantity"] },
  { name: "blank item", body: { item: "  ", quantity: 1 }, fields: ["item"] },
  { name: "51 character item", body: { item: "x".repeat(51), quantity: 1 }, fields: ["item"] },
  { name: "empty body", body: {}, fields: ["item", "quantity"] },
  { name: "client-set price", body: { item: "Pen", quantity: 1, totalCents: 1 }, fields: ["body"] },
])("[P0] $name is refused and nothing is saved", async ({ body, fields }) => {
  const response = await request(app).post("/orders").send(body);
  expect(response.status).toBe(400);
  expect(response.body).toEqual({ error: "invalid_order", fields });
  expect(orderCount()).toBe(0);
});

test("[P0] an item that is out of stock is not sold", async () => {
  available = false;
  const response = await request(app).post("/orders").send({ item: "Pen", quantity: 1 });
  expect(response.status).toBe(409);
  expect(response.body).toEqual({ error: "out_of_stock" });
  expect(orderCount()).toBe(0);
});

test.each([
  { name: "broken JSON", body: '{"item":', status: 400, error: "invalid_json" },
  {
    name: "a huge body",
    body: `{"item":"${"x".repeat(11_000)}"}`,
    status: 413,
    error: "too_large",
  },
])("[P1] $name gets a clear $status", async ({ body, status, error }) => {
  const response = await request(app).post("/orders").type("json").send(body);
  expect(response.status).toBe(status);
  expect(response.body).toEqual({ error });
});

test.each(["999", "abc", "-1", "1%20OR%201=1"])("[P1] unknown id %s is a 404", async (id) => {
  await request(app).post("/orders").send({ item: "Pen", quantity: 1 });
  const response = await request(app).get(`/orders/${id}`);
  expect(response.status).toBe(404);
  expect(response.body).toEqual({ error: "not_found" });
});

test("[P1] SQL in a field is stored as plain text", async () => {
  const item = "'); DROP TABLE orders;--";
  const { body } = await request(app).post("/orders").send({ item, quantity: 1 });
  expect((await request(app).get(`/orders/${body.id}`)).body.item).toBe(item);
});

test("[P0] a database failure is a 500 that leaks no details", async () => {
  db.exec("DROP TABLE orders");
  const response = await request(app).post("/orders").send({ item: "Pen", quantity: 1 });
  expect(response.status).toBe(500);
  expect(response.body).toEqual({ error: "internal_error" });
});
