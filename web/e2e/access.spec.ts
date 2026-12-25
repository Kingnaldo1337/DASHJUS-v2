import AxeBuilder from "@axe-core/playwright";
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
  await page.goto("/");
  expect(new URL(page.url()).port).toBe("8011");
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
  await page.getByLabel("Mês inicial").fill("2025-05");
  await page.getByLabel("Mês final").fill("2025-05");
  const response = page.waitForResponse((r) =>
    r.url().includes("/api/metrics?start=2025-05-01&end=2025-05-31"),
  );
  await page.getByText("Aplicar filtros").click();
  expect((await (await response).json()).total).toBe(12);
  await page
    .getByRole("combobox", { name: "Demanda", exact: true })
    .selectOption("Exame");
  await page.getByText("Aplicar filtros").click();
  await expect(page.getByText(/Período protegido/)).toBeVisible();
  const costs = page
    .locator(".cards")
    .getByRole("article")
    .filter({ hasText: "Custo Total" });
  await expect(costs).toHaveCount(0);
  await expect(page.locator(".cards")).toHaveCount(0);
  await expect(page.getByLabel("Mês inicial")).toHaveAccessibleDescription(
    /Escolha meses completos/,
  );
  await expect(page.getByRole("alert")).toContainText("Período protegido");
  expect(
    (await new AxeBuilder({ page }).analyze()).violations.map((v) => v.id),
  ).toEqual([]);
  await page.screenshot({ path: "/tmp/period21.png", animations: "disabled" });
  await page.getByRole("button", { name: /Limpar/ }).click();
  await expect(costs).toBeVisible();
  await expect(costs).toContainText("265.612,50");
  await expect(page.getByLabel("Mês inicial")).toHaveValue("");
  await expect(page.getByLabel("Mês final")).toHaveValue("");
  await page.getByText("Filtros avançados").click();
  const minAge = page.getByLabel("Idade mínima");
  const maxAge = page.getByLabel("Idade máxima");
  await expect(minAge).toHaveAccessibleDescription(/faixas completas/);
  await minAge.selectOption("20");
  await page.getByText("Aplicar filtros").click();
  await expect(page.getByRole("alert")).toContainText("Faixa etária protegida");
  await expect(costs).toHaveCount(0);
  await page.getByRole("alert").scrollIntoViewIfNeeded();
  await page.screenshot({ path: "/tmp/ages22.png", animations: "disabled" });
  await maxAge.selectOption("39");
  await page.getByText("Aplicar filtros").click();
  await expect(costs).toContainText("168.075,00");
  await page.getByText("Base analítica protegida").click();
  await expect(page.getByText(/Para exportar, limpe os filtros/)).toBeVisible();
  await expect(page.locator('a[href*="/api/exports/"]')).toHaveCount(0);
  await page.getByRole("button", { name: /Limpar/ }).click();
  await expect(page.locator('a[href*="/api/exports/"]')).toHaveCount(2);
  await page.getByRole("button", { name: "Pacientes", exact: true }).click();
  const social = page.getByRole("region", { name: "Indicadores sociais" });
  await expect(social).toBeVisible();
  await page
    .getByRole("combobox", { name: "Demanda", exact: true })
    .selectOption("Exame");
  await page.getByText("Aplicar filtros").click();
  await expect(
    page.getByText(/Para proteger o perfil dos pacientes/),
  ).toBeVisible();
  await expect(social).toHaveCount(0);
  await expect(
    page.getByText(/Disponível apenas na visão municipal completa/),
  ).toBeVisible();
  await page.getByRole("button", { name: /Limpar/ }).click();
  await expect(social).toBeVisible();
  await page.getByRole("button", { name: "Gestão interna" }).click();
  const plan = page.getByRole("region", { name: "Planejamento municipal" });
  await plan.getByText("Configurar revisão").click();
  await plan
    .getByLabel("Equipe responsável")
    .selectOption("Vigilância em saúde");
  await plan.getByLabel("Intervalo em dias").fill("7");
  await plan.getByText("Salvar planejamento").click();
  await expect(plan.getByText("Planejamento salvo.")).toBeVisible();
  await expect(
    plan.getByText("Vigilância em saúde · A cada 7 dias"),
  ).toBeVisible();
  await expect(plan.getByText(/Próxima revisão/)).toHaveCount(0);
  await page.getByLabel("Usuário local").fill("amostra");
  await page.getByLabel("Paciente sintético").fill("3");
  await page.getByRole("button", { name: "Cadastrar" }).click();
  const account = page.locator("p").filter({ hasText: "amostra" });
  await expect(account).toContainText("Ativa");
  page.once("dialog", (d) => d.accept());
  await account.getByText("Suspender").click();
  await expect(account).toContainText("Suspensa");
  await expect(page.getByText("Vila Aurora · PE · Nordeste")).toBeVisible();
  await page.getByLabel("Usuário local").fill("operador");
  await page
    .getByRole("combobox", { name: "Perfil", exact: true })
    .selectOption("gestor");
  await page.getByRole("button", { name: "Cadastrar" }).click();
  const operator = page.locator("p").filter({ hasText: "operador" });
  page.once("dialog", (d) => d.accept());
  await operator.getByText("Autorizar importação").click();
  await expect(operator.getByText("Revogar importação")).toBeVisible();
  await page.setViewportSize({ width: 390, height: 900 });
  const accounts = page
    .locator("section")
    .filter({ has: page.getByRole("heading", { name: "Contas do município" }) })
    .last();
  await accounts.screenshot({
    path: "/tmp/accounts13.png",
    animations: "disabled",
  });
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBeTruthy();
  expect(
    (await new AxeBuilder({ page }).analyze()).violations.map((v) => v.id),
  ).toEqual([]);
  page.once("dialog", (d) => d.accept());
  await operator.getByText("Revogar importação").click();
  await expect(operator.getByText("Autorizar importação")).toBeVisible();
  const download = page.waitForEvent("download");
  await page.getByText("modelo sintético de Excel").click();
  const path = await (await download).path();
  await page.getByLabel("Planilha sintética").setInputFiles(path);
  await page.getByText("Importar lote").click();
  await expect(page.getByText(/Registros importados: 1/)).toBeVisible();
  await expect(
    page.getByText(/cinco pessoas distintas no município/),
  ).toBeVisible();
  const summary = await page.request.get("/api/metrics");
  expect(summary.status()).toBe(200);
  expect((await summary.json()).total).toBe(90);
  await expect(plan.getByText(/Próxima revisão em/)).toBeVisible();
  await plan.evaluate((el) =>
    el.scrollIntoView({ block: "center", behavior: "instant" }),
  );
  await plan.screenshot({ path: "/tmp/plan15.png", animations: "disabled" });
  const history = page.getByRole("region", {
    name: "Histórico de importações",
  });
  await expect(history.getByText("Conferência pendente")).toBeVisible();
  await history.getByText("Conferir lote").click();
  const review = history.getByLabel("Resultado da conferência");
  await review.fill("Amostra sintética verificada.");
  await history.getByLabel(/Conferi a origem/).check();
  await history.evaluate((el) =>
    el.scrollIntoView({ behavior: "instant", block: "start" }),
  );
  await history.screenshot({
    path: "/tmp/batch14.png",
    animations: "disabled",
  });
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBeTruthy();
  expect(
    (await new AxeBuilder({ page }).analyze()).violations.map((v) => v.id),
  ).toEqual([]);
  await history.getByRole("button", { name: "Registrar conferência" }).click();
  await expect(history.getByText("Conferência registrada.")).toBeVisible();
  await expect(
    history.getByText("Amostra sintética verificada."),
  ).toBeVisible();
  await page.getByText("Importar lote").click();
  await expect(page.getByText(/duplicidade/)).toBeVisible();
  await expect(history.getByRole("listitem")).toHaveCount(2);
  await expect(history.getByRole("listitem").first()).toContainText(
    "Processo duplicado",
  );
  await expect(
    history.getByText("Amostra sintética verificada."),
  ).toBeVisible();
  await history.screenshot({
    path: "/tmp/batch14done.png",
    animations: "disabled",
  });
  for (let attempt = 3; attempt <= 6; attempt++) {
    const response = page.waitForResponse(
      (r) =>
        r.url().endsWith("/api/imports") && r.request().method() === "POST",
    );
    await page.getByText("Importar lote").click();
    expect((await response).status()).toBe(attempt === 6 ? 429 : 409);
  }
  await expect(page.getByText(/Limite atingido/)).toBeVisible();
  await expect(history.getByRole("listitem")).toHaveCount(5);
  await page.getByText("Sair").click();
  await expect(page.getByText("Entrar com verificação")).toBeVisible();
});
