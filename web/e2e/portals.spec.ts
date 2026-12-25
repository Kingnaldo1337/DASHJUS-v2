import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
for (const width of [390, 1440]) {
  test("Gestor e paciente " + width, async ({ page }) => {
    const errors: string[] = [];
    page.on("pageerror", (e) => errors.push(e.message));
    await page.setViewportSize({ width, height: 900 });
    await page.goto("/");
    await page.getByText("Portal do gestor").click();
    await expect(page.getByText("90", { exact: true })).toBeVisible();
    await expect(page.locator(".js-plotly-plot")).toHaveCount(4);
    expect(
      await page
        .locator("nav button")
        .evaluateAll((nodes) =>
          nodes.every((n) => n.scrollWidth <= n.clientWidth + 1),
        ),
    ).toBeTruthy();
    await expect(
      page.locator(".js-plotly-plot .barlayer path").first(),
    ).toBeVisible();
    await page.screenshot({ path: "/tmp/manager" + width + ".png" });
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBeTruthy();
    const report = await new AxeBuilder({ page }).analyze();
    expect(report.violations.map((v) => v.id)).toEqual([]);
    await page.getByRole("combobox").selectOption("Exame");
    await page.getByText("Aplicar filtros").click();
    await expect(page.getByText("30", { exact: true }).first()).toBeVisible();
    await page.getByRole("button", { name: "Competência" }).click();
    await expect(page.getByText("Competência judicial simulada")).toBeVisible();
    await page.getByText("Sair").click();
    await page.getByText("Portal do paciente").click();
    await expect(page.getByRole("combobox").locator("option")).toHaveCount(3);
    await page.getByRole("combobox").selectOption("121");
    await expect(page.getByText("Atendimento atrasado")).toBeVisible();
    await expect(page.getByText(/Prazo vencido/)).toBeVisible();
    const health = page
      .locator("article")
      .filter({ hasText: "Atendimento atrasado" });
    await expect(health).toContainText(
      "Próxima etapa prevista na Saúde · Realização da cirurgia",
    );
    await expect(health).toContainText(
      "A previsão não confirma o atendimento.",
    );
    await expect(
      page.getByText(/Próximo passo na Justiça · Acompanhar eventual recurso/),
    ).toBeVisible();
    await health.scrollIntoViewIfNeeded();
    await page.screenshot({
      path: "/tmp/steps17-" + width + ".png",
      animations: "disabled",
    });
    const accessibility = await new AxeBuilder({ page }).analyze();
    expect(accessibility.violations.map((v) => v.id)).toEqual([]);
    await page.screenshot({ path: "/tmp/patient" + width + ".png" });
    await page.getByRole("button", { name: "Meus processos" }).click();
    await expect(page.locator("article")).toHaveCount(3);
    const requests: string[] = [];
    page.on("request", (request) => {
      if (request.url().includes("/cases/search")) requests.push(request.url());
    });
    await expect(page.getByLabel("Ordenar por")).toHaveCount(0);
    await page.getByRole("searchbox").fill(" SENTENCA ");
    await expect(
      page.locator("article").filter({ hasText: "Processo #1 ·" }),
    ).toContainText("Sentença");
    await page.getByRole("searchbox").fill("#31");
    await expect(page.locator("article")).toHaveCount(0);
    await page.getByRole("searchbox").fill("#121");
    await expect(page.locator("article")).toHaveCount(1);
    await page.getByText("Histórico de movimentações").click();
    await expect(page.getByText(/Ajuizamento/)).toBeVisible();
    const download = page.waitForEvent("download");
    await page.getByText("Baixar resumo em PDF").click();
    expect((await download).suggestedFilename()).toBe("resumo.pdf");
    expect(requests).toEqual([]);
    expect(errors).toEqual([]);
  });
}

test("Ajuda isolada e relato", async ({ page }) => {
  await page.goto("/");
  await page.getByText("Portal do paciente").click();
  await page.getByText("Ajuda e contato").click();
  await expect(page.locator("iframe")).toHaveCount(0);
  await page.context().route("https://vlibras.gov.br/**", (route) =>
    route.fulfill({
      contentType: "text/javascript",
      body: 'document.body.dataset.widget="loaded"',
    }),
  );
  await page.getByText("Ativar VLibras").click();
  const frame = page.frameLocator("iframe");
  await expect(frame.locator("body")).toHaveAttribute("data-widget", "loaded");
  await expect(frame.locator("body")).not.toContainText("Vila Aurora");
  await page.getByText("Fechar VLibras").click();
  await page
    .getByLabel("Descrição fictícia")
    .fill("Teste de navegação sintético");
  await page.getByText("Enviar relato").click();
  await expect(page.getByText("Relato recebido.")).toBeVisible();
});

test("Limpa os dados exibidos ao expirar a sessão", async ({ page }) => {
  await page.clock.install();
  await page.goto("/");
  await page.getByText("Portal do paciente").click();
  await expect(page.getByText("2. Veja como está agora")).toBeVisible();
  await page.clock.fastForward(31 * 60 * 1000);
  await expect(
    page.getByText("Sessão encerrada. Entre novamente."),
  ).toBeVisible();
  await expect(page.getByText("2. Veja como está agora")).toHaveCount(0);
});

test("Combina filtros e suprime grupos pequenos", async ({ page }) => {
  await page.goto("/");
  await page.getByText("Portal do gestor").click();
  await expect(page.getByText(/Taxa de liminares · Suprimido/)).toBeVisible();
  await page.getByText("Filtros avançados").click();
  await page.getByLabel("Acordo", { exact: true }).check();
  await page.getByText("Aplicar filtros").click();
  await expect(page.getByText("Não se aplica", { exact: true })).toHaveCount(2);
  await page
    .getByRole("combobox", { name: "Demanda", exact: true })
    .selectOption("Exame");
  await page.getByText("Aplicar filtros").click();
  await expect(page.getByText(/Recorte protegido/)).toBeVisible();
  await page.getByText("Limpar", { exact: true }).click();
  await expect(page.getByText("90", { exact: true })).toBeVisible();
});

test("Oculta dados após inatividade antes do limite absoluto", async ({
  page,
}) => {
  await page.clock.install();
  await page.goto("/");
  await page.getByText("Portal do paciente").click();
  await expect(page.getByText("2. Veja como está agora")).toBeVisible();
  await page.clock.fastForward(14 * 60 * 1000);
  await expect(page.getByText("2. Veja como está agora")).toBeVisible();
  await page.clock.fastForward(2 * 60 * 1000);
  await expect(
    page.getByText("Sessão encerrada. Entre novamente."),
  ).toBeVisible();
  await expect(page.getByText("2. Veja como está agora")).toHaveCount(0);
});
