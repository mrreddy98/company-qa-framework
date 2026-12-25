import { DatabaseSync } from "node:sqlite";
import { Ajv2020 } from "ajv/dist/2020.js";
import request from "supertest";
import { beforeEach, expect, test } from "vitest";
import spec from "../../openapi.json" with { type: "json" };
import { createApp } from "../../src/app.ts";
import { OrderStore } from "../../src/orders.ts";
import { StockUnavailable, type InStock } from "../../src/stock.ts";

const ajv = new Ajv2020({ strict: false, allErrors: true }).addSchema(spec, "api");
const VALID = { item: "Pen", quantity: 1 };

let app: ReturnType<typeof createApp>;
let inStock: InStock;
beforeEach(() => {
  inStock = async () => true;
  app = createApp(new OrderStore(new DatabaseSync(":memory:")), (item) => inStock(item));
});

// One line per response in openapi.json.
const cases = [
  { key: "post /orders 201", send: () => request(app).post("/orders").send(VALID) },
  { key: "post /orders 400", send: () => request(app).post("/orders").send({}) },
  {
    key: "post /orders 409",
    send: () => {
      inStock = async () => false;
      return request(app).post("/orders").send(VALID);
    },
  },
  {
    key: "post /orders 503",
    send: () => {
      inStock = () => Promise.reject(new StockUnavailable());
      return request(app).post("/orders").send(VALID);
    },
  },
  {
    key: "get /orders/{id} 200",
    send: async () => {
      await request(app).post("/orders").send(VALID);
      return request(app).get("/orders/1");
    },
  },
  { key: "get /orders/{id} 404", send: () => request(app).get("/orders/1") },
];

test.each(cases)("[P0] $key matches the OpenAPI schema", async ({ key, send }) => {
  const [method, path, status] = key.split(" ") as [string, string, string];
  const pointer = [path, method, "responses", status, "content", "application/json", "schema"]
    .map((part) => encodeURIComponent(part.replaceAll("~", "~0").replaceAll("/", "~1")))
    .join("/");
  const response = await send();
  expect(response.status).toBe(Number(status));
  const validate = ajv.compile({ $ref: `api#/paths/${pointer}` });
  expect(validate(response.body) ? [] : validate.errors).toEqual([]);
});

test("[P1] every documented response has a case above", () => {
  const documented = Object.entries(spec.paths).flatMap(([path, methods]) =>
    Object.entries(methods).flatMap(([method, operation]) =>
      Object.keys(operation.responses).map((status) => `${method} ${path} ${status}`),
    ),
  );
  expect(cases.map((c) => c.key).sort()).toEqual(documented.sort());
});
