import { expect, test } from "vitest";
import { RateLimitError } from "./client";

test.each([
  ["12", "1 minuto"],
  ["61", "2 minutos"],
  ["invalid", "5 minutos"],
  ["0", "5 minutos"],
])("interpreta o prazo de nova tentativa %s", (delay, expected) => {
  const response = new Response(null, {
    status: 429,
    headers: { "Retry-After": delay },
  });
  expect(new RateLimitError(response).message).toContain(expected);
});
