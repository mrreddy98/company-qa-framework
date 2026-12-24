// Short load check. It fails the build when the API gets slow or returns errors.
import { DatabaseSync } from "node:sqlite";
import type { AddressInfo } from "node:net";
import autocannon from "autocannon";
import { createApp } from "../../src/app.ts";
import { OrderStore } from "../../src/orders.ts";

const MAX_P99_MS = Number(process.env.MAX_P99_MS ?? 200); // agree this number per API

const store = new OrderStore(new DatabaseSync(":memory:"));
store.add({ item: "Pen", quantity: 1, totalCents: 250 });
const server = createApp(store, async () => true).listen(0, "127.0.0.1", async () => {
  const { port } = server.address() as AddressInfo;
  const result = await autocannon({
    url: `http://127.0.0.1:${port}/orders/1`,
    connections: 20,
    duration: 5,
  });
  server.close();
  const failures = result.errors + result.timeouts + result.non2xx;
  console.log(`${result["2xx"]} ok, ${failures} failed, p99 ${result.latency.p99} ms`);
  if (result["2xx"] === 0 || failures > 0 || result.latency.p99 > MAX_P99_MS) process.exitCode = 1;
});
