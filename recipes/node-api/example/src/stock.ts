export class StockUnavailable extends Error {}

export type InStock = (item: string) => Promise<boolean>;

/** Ask the stock service. A slow or broken service must not hang our own API. */
export function stockClient(baseUrl: string, timeoutMs = 500): InStock {
  return async (item) => {
    try {
      const response = await fetch(`${baseUrl}/stock/${encodeURIComponent(item)}`, {
        signal: AbortSignal.timeout(timeoutMs),
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const body = (await response.json()) as { available: boolean };
      return body.available === true;
    } catch (cause) {
      throw new StockUnavailable("stock service unavailable", { cause });
    }
  };
}
