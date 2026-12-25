import { test, expect } from "@playwright/test";

test("Cabeçalhos de segurança e isolamento da sessão anônima", async ({
  page,
}) => {
  const documentResponse = await page.goto("/");
  expect(documentResponse?.status()).toBe(200);
  const denied = await page.request.get("/api/home");
  expect(denied.status()).toBe(401);
  const mode = await page.request.get("/api/mode");
  expect(mode.status()).toBe(200);
  const replies = [denied.headers(), mode.headers()];
  if (process.env.DJ_STACK === "1") {
    const headers = documentResponse!.headers();
    replies.push(headers);
    const directives = headers["content-security-policy"]
      .split(";")
      .map((entry) => entry.trim());
    expect(directives).toEqual(
      expect.arrayContaining([
        "default-src 'self'",
        "script-src 'self'",
        "frame-ancestors 'none'",
        "base-uri 'none'",
        "object-src 'none'",
      ]),
    );
  }
  for (const headers of replies) {
    expect(headers).toMatchObject({
      "cache-control": "no-store",
      "x-content-type-options": "nosniff",
      "x-frame-options": "DENY",
      "referrer-policy": "no-referrer",
    });
  }
});
