import { mkdtempSync, rmSync } from "node:fs";
import { createServer, type RequestListener, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { DatabaseSync } from "node:sqlite";
import request from "supertest";
import { afterEach, beforeEach, expect, test } from "vitest";
import { createApp } from "../../src/app.ts";
import { OrderStore } from "../../src/orders.ts";
import { stockClient } from "../../src/stock.ts";

const ORDER = { item: "Pen", quantity: 1 };
const answer: RequestListener = (_req, res) => res.end('{"available":true}');

// A real stock service on a local port, so real timeouts and broken connections are tested.
let stock: Server;
let behave: RequestListener;
let app: ReturnType<typeof createApp>;

beforeEach(async () => {
  behave = answer;
  stock = createServer((req, res) => behave(req, res));
  await new Promise<void>((ready) => stock.listen(0, "127.0.0.1", ready));
  const { port } = stock.address() as AddressInfo;
  const store = new OrderStore(new DatabaseSync(":memory:"));
  app = createApp(store, stockClient(`http://127.0.0.1:${port}`, 100));
});
afterEach(() => {
  stock.closeAllConnections();
  stock.close();
});

test.each<{ name: string; broken: RequestListener }>([
  { name: "never answers", broken: () => {} },
  { name: "drops the connection", broken: (req) => req.socket.destroy() },
  { name: "answers 500", broken: (_req, res) => res.writeHead(500).end() },
  { name: "answers with rubbish", broken: (_req, res) => res.end("<html>") },
])("[P0] when the stock service $name, orders fail fast and recover", async ({ broken }) => {
  behave = broken;
  const started = performance.now();
  const refused = await request(app).post("/orders").send(ORDER);
  expect(performance.now() - started).toBeLessThan(2000); // far below any browser timeout
  expect(refused.status).toBe(503);
  expect(refused.headers["retry-after"]).toBe("5");
  expect((await request(app).get("/orders/1")).status).toBe(404); // nothing was saved

  behave = answer;
  expect((await request(app).post("/orders").send(ORDER)).status).toBe(201);
});

test("[P0] orders survive a restart", async () => {
  const folder = mkdtempSync(join(tmpdir(), "orders-"));
  try {
    for (const step of ["before", "after"]) {
      const db = new DatabaseSync(join(folder, "orders.db"));
      const restarted = createApp(new OrderStore(db), async () => true);
      if (step === "before") await request(restarted).post("/orders").send(ORDER);
      else expect((await request(restarted).get("/orders/1")).body.item).toBe("Pen");
      db.close();
    }
  } finally {
    rmSync(folder, { recursive: true });
  }
});
