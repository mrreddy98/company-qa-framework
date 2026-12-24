import express, { type ErrorRequestHandler, type Express } from "express";
import { z } from "zod";
import type { OrderStore } from "./orders.ts";
import { MAX_QUANTITY, totalCents } from "./price.ts";
import { StockUnavailable, type InStock } from "./stock.ts";

const UNIT_CENTS = 250;

const NewOrder = z.strictObject({
  item: z.string().trim().min(1).max(50),
  quantity: z.int().min(1).max(MAX_QUANTITY),
});

/** Build the app without opening a port, so tests can call it directly. */
export function createApp(store: Pick<OrderStore, "add" | "find">, inStock: InStock): Express {
  const app = express();
  app.disable("x-powered-by");
  app.use(express.json({ limit: "10kb" }));

  app.post("/orders", async (req, res) => {
    const parsed = NewOrder.safeParse(req.body);
    if (!parsed.success) {
      const fields = [...new Set(parsed.error.issues.map((i) => i.path.join(".") || "body"))];
      res.status(400).json({ error: "invalid_order", fields });
      return;
    }
    const { item, quantity } = parsed.data;
    if (!(await inStock(item))) {
      res.status(409).json({ error: "out_of_stock" });
      return;
    }
    const order = store.add({ item, quantity, totalCents: totalCents(quantity, UNIT_CENTS) });
    res.status(201).location(`/orders/${order.id}`).json(order);
  });

  app.get("/orders/:id", (req, res) => {
    const order = /^\d{1,15}$/.test(req.params.id) ? store.find(Number(req.params.id)) : undefined;
    if (order) res.json(order);
    else res.status(404).json({ error: "not_found" });
  });

  app.use((_req, res) => {
    res.status(404).json({ error: "not_found" });
  });

  const onError: ErrorRequestHandler = (error, _req, res, next) => {
    if (res.headersSent) return next(error);
    if (error instanceof StockUnavailable) {
      res.status(503).set("Retry-After", "5").json({ error: "try_again_later" });
      return;
    }
    const status = error.status === 400 || error.status === 413 ? error.status : 500;
    // The client gets a code, never the message or stack trace.
    const codes: Record<number, string> = { 400: "invalid_json", 413: "too_large" };
    res.status(status).json({ error: codes[status] ?? "internal_error" });
  };
  app.use(onError);
  return app;
}
