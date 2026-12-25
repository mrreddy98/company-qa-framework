import { useState, type FormEvent } from "react";
import { quantityError } from "./quantity";

type Status =
  | { kind: "idle" }
  | { kind: "saving" }
  | { kind: "saved"; id: string }
  | { kind: "failed"; message: string };

export function OrderForm() {
  const [quantity, setQuantity] = useState("1");
  const [error, setError] = useState<string | null>(null);
  const [status, setStatus] = useState<Status>({ kind: "idle" });
  const saving = status.kind === "saving";

  async function submit(event: FormEvent) {
    event.preventDefault();
    const problem = quantityError(quantity);
    setError(problem);
    if (problem) return;

    setStatus({ kind: "saving" });
    try {
      const response = await fetch("/api/orders", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ quantity: Number(quantity) }),
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const order = (await response.json()) as { id: string };
      setStatus({ kind: "saved", id: order.id });
    } catch {
      setStatus({ kind: "failed", message: "Your order was not placed. Try again." });
    }
  }

  return (
    <form noValidate onSubmit={submit} className="mt-4 flex flex-col gap-2">
      <label htmlFor="quantity">Quantity</label>
      <input
        id="quantity"
        inputMode="numeric"
        value={quantity}
        onChange={(event) => setQuantity(event.target.value)}
        aria-invalid={error !== null}
        aria-describedby={error ? "quantity-error" : undefined}
        className={`rounded border p-2 ${error ? "border-red-700" : "border-gray-500"}`}
      />
      {error && (
        <p id="quantity-error" className="text-red-700">
          {error}
        </p>
      )}
      <button
        disabled={saving}
        className="rounded bg-blue-700 px-4 py-2 text-white disabled:bg-gray-600 sm:self-start"
      >
        {saving ? "Placing order..." : "Place order"}
      </button>
      <p role="status">{status.kind === "saved" && `Order ${status.id} placed`}</p>
      {status.kind === "failed" && (
        <p role="alert" className="text-red-700">
          {status.message}
        </p>
      )}
    </form>
  );
}
