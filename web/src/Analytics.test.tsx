// @vitest-environment jsdom
import { test, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { Analytics } from "./Analytics";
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
