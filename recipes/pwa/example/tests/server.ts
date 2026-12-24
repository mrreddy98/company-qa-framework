import { readFile } from "node:fs/promises";
import { createServer } from "node:http";
import type { AddressInfo } from "node:net";
import { join, normalize } from "node:path";
import { fileURLToPath } from "node:url";

const PUBLIC = fileURLToPath(new URL("../public", import.meta.url));
const TYPES: Record<string, string> = {
  html: "text/html",
  js: "text/javascript",
  png: "image/png",
  webmanifest: "application/manifest+json",
};

/** A local server that tests can update (`version`), break (`broken`) and stop (`stop`). */
export async function startServer() {
  const state = { version: "1", broken: "" };
  const server = createServer(async (req, res) => {
    const path = normalize(new URL(req.url ?? "/", "http://localhost").pathname);
    const file = path === "/" ? "/index.html" : path;
    if (path === state.broken) return res.writeHead(500).end();
    try {
      const body = await readFile(join(PUBLIC, file));
      const type = TYPES[file.split(".").pop() ?? ""] ?? "application/octet-stream";
      res.setHeader("Content-Type", type);
      const isText = /html|javascript/.test(type);
      res.end(isText ? body.toString().replaceAll("__VERSION__", state.version) : body);
    } catch {
      res.writeHead(404).end();
    }
  });
  await new Promise<void>((ready) => server.listen(0, "127.0.0.1", ready));
  const { port } = server.address() as AddressInfo;
  return {
    state,
    url: `http://127.0.0.1:${port}`,
    stop: () => {
      server.closeAllConnections();
      server.close();
    },
  };
}
