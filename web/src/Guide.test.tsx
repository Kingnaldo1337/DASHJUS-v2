// @vitest-environment jsdom
import { test, expect } from "vitest";
import { answer } from "./Guide";
test("orienta sobre decisão sem consulta de registros", () =>
  expect(answer("decisão?", false)).toContain("não comprova"));
test("orienta por perfil", () =>
  expect(answer("pdf", true)).not.toBe(answer("pdf", false)));
