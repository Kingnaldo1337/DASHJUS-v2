import { test, expect } from "@playwright/test";
import { execFileSync } from "node:child_process";
import { randomBytes } from "node:crypto";

test("Ativação e revisão de acesso com segundo fator", async ({ page }) => {
  const invite = execFileSync(
    "python",
    ["-c", "from access import issue;print(issue('gestor'))"],
    { cwd: "../backend" },
  )
    .toString()
    .trim();
  await page.goto("http://127.0.0.1:8011");
  await page.getByText("Ativar ou recuperar com convite").click();
  await page.getByLabel("Usuário").fill("gestor");
  await page.getByLabel("Convite local").fill(invite);
  await page.getByLabel("Nova senha").fill(randomBytes(20).toString("hex"));
  const secret = await page.locator("code").innerText();
  const code = execFileSync(
    "python",
    [
      "-c",
      "import pyotp,sys,time; t=time.time()%30; time.sleep(30-t+0.1 if t>26 else 0);print(pyotp.TOTP(sys.stdin.read()).now())",
    ],
    { input: secret },
  )
    .toString()
    .trim();
  await page.getByLabel("Código do autenticador").fill(code);
  await page.getByRole("button", { name: "Entrar", exact: true }).click();
  await page.getByRole("button", { name: "Gestão interna" }).click();
  await page.getByLabel("Usuário local").fill("amostra");
  await page.getByLabel("Paciente sintético").fill("3");
  await page.getByRole("button", { name: "Cadastrar" }).click();
  const account = page.locator("p").filter({ hasText: "amostra" });
  await expect(account).toContainText("Ativa");
  page.once("dialog", (d) => d.accept());
  await account.getByText("Suspender").click();
  await expect(account).toContainText("Suspensa");
  const download = page.waitForEvent("download");
  await page.getByText("modelo sintético de Excel").click();
  const path = await (await download).path();
  await page.getByLabel("Planilha sintética").setInputFiles(path);
  await page.getByText("Importar lote").click();
  await expect(page.getByText(/Registros importados: 1/)).toBeVisible();
  await page.getByText("Importar lote").click();
  await expect(page.getByText(/duplicidade/)).toBeVisible();
  for (let attempt = 3; attempt <= 6; attempt++) {
    const response = page.waitForResponse(
      (r) =>
        r.url().endsWith("/api/imports") && r.request().method() === "POST",
    );
    await page.getByText("Importar lote").click();
    expect((await response).status()).toBe(attempt === 6 ? 429 : 409);
  }
  await expect(page.getByText(/Limite atingido/)).toBeVisible();
  await page.getByText("Sair").click();
  await expect(page.getByText("Entrar com verificação")).toBeVisible();
});
