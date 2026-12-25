import type { DatabaseSync } from "node:sqlite";

export interface Order {
  id: number;
  item: string;
  quantity: number;
  totalCents: number;
}

export class OrderStore {
  private readonly db: DatabaseSync;

  constructor(db: DatabaseSync) {
    this.db = db;
    db.exec(`CREATE TABLE IF NOT EXISTS orders (
      id INTEGER PRIMARY KEY,
      item TEXT NOT NULL,
      quantity INTEGER NOT NULL CHECK (quantity BETWEEN 1 AND 99),
      totalCents INTEGER NOT NULL
    )`);
  }

  add(order: Omit<Order, "id">): Order {
    const { lastInsertRowid } = this.db
      .prepare("INSERT INTO orders (item, quantity, totalCents) VALUES (?, ?, ?)")
      .run(order.item, order.quantity, order.totalCents);
    return { id: Number(lastInsertRowid), ...order };
  }

  find(id: number): Order | undefined {
    const row = this.db.prepare("SELECT * FROM orders WHERE id = ?").get(id);
    return row ? ({ ...row } as unknown as Order) : undefined;
  }
}
