// @vitest-environment jsdom
import { test, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { Analytics, monthBoundary } from "./Analytics";
import { money } from "./client";
test("formata reais", () => expect(money(1234.56)).toContain("1.234,56"));
test("oculta métricas de grupos pequenos", async () => {
  vi.stubGlobal(
    "fetch",
    async () => new Response(JSON.stringify({ protected: true })),
  );
  render(<Analytics page="Visão Geral" />);
  expect(await screen.findByText(/Recorte protegido/)).toBeTruthy();
  expect(screen.queryByText("Custo Total")).toBeNull();
  vi.unstubAllGlobals();
});

test("limites de meses em UTC preservam fevereiro e a virada do ano", () => {
  expect(monthBoundary("2024-02", false)).toBe("2024-02-01");
  expect(monthBoundary("2024-02", true)).toBe("2024-02-29");
  expect(monthBoundary("2025-02", true)).toBe("2025-02-28");
  expect(monthBoundary("2025-12", true)).toBe("2025-12-31");
});
