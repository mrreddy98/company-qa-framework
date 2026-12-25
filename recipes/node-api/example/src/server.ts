import { DatabaseSync } from "node:sqlite";
import { createApp } from "./app.ts";
import { OrderStore } from "./orders.ts";
import { stockClient } from "./stock.ts";

const { DB_PATH = ":memory:", PORT = "3000", STOCK_URL } = process.env;
if (!STOCK_URL) throw new Error("Set STOCK_URL to the address of the stock service");

const store = new OrderStore(new DatabaseSync(DB_PATH));
createApp(store, stockClient(STOCK_URL)).listen(Number(PORT));
