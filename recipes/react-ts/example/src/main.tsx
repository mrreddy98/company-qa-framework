import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { OrderForm } from "./OrderForm";
import "./styles.css";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <main className="mx-auto max-w-md p-4">
      <h1 className="text-2xl font-bold">New order</h1>
      <OrderForm />
    </main>
  </StrictMode>,
);
