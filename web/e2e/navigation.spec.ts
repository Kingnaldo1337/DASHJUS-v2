import AxeBuilder from "@axe-core/playwright";
import { test, expect } from "@playwright/test";

test("Menu do gestor e análises por área", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto("/");
  await page.getByText("Portal do gestor").click();
  await expect(page.locator("nav button")).toHaveCount(11);
  for (const [name, title] of Object.entries({
    "Visão Geral": "Tipos de demanda",
    Demandas: "Itens demandados",
    Medicamentos: "Componente da assistência farmacêutica",
    Competência: "Competência judicial simulada",
    Geografia: "Processos por município autorizado",
    Custos: "Custo por tipo de demanda (R$)",
    Pacientes: "Pacientes por década de idade",
  })) {
    await page.getByRole("button", { name, exact: true }).click();
    await expect(
      page.getByRole("heading", { name: title, exact: true }),
    ).toBeVisible();
    await expect(page.locator(".barlayer path").first()).toBeVisible();
    if (name === "Demandas") {
      await expect(page.getByText("44 (48,9%)", { exact: true })).toBeVisible();
      await expect(
        page.getByText(
          "Revisar fila, prioridade e prazo do fluxo administrativo.",
        ),
      ).toBeVisible();
      await page
        .getByRole("heading", { name: "Triagem administrativa" })
        .scrollIntoViewIfNeeded();
      await page.screenshot({ path: "/tmp/triagem.png" });
    }
    if (name === "Medicamentos") {
      await expect(page.getByText("50%", { exact: true })).toBeVisible();
      await expect(
        page.getByText("Estimativa por administração"),
      ).toBeVisible();
      await expect(
        page.getByText("Dispensação administrativa", { exact: true }),
      ).toBeVisible();
    }
  }
  for (const name of ["Processos", "Andamento"]) {
    await page.getByRole("button", { name, exact: true }).click();
    if (name === "Andamento") {
      await expect(page.getByText("Andamento no recorte")).toBeVisible();
      await expect(page.getByText("47", { exact: true })).toBeVisible();
      await expect(
        page.getByRole("heading", { name: "Cumprimento na rede de saúde" }),
      ).toBeVisible();
    }
    await page.getByRole("searchbox").fill("#121");
    await expect(page.locator("article")).toHaveCount(1);
  }
  await page.getByText("Gestão interna").click();
  await expect(page.getByText("Atividade recente")).toBeVisible();
  await expect(page.getByText("Cadastrar", { exact: true })).toHaveCount(0);
  await page.getByText("Ajuda e feedback").click();
  await page.getByText("Questionário de usabilidade").click();
  const survey = page
    .locator("form")
    .filter({ hasText: "Enviar questionário" });
  await expect(survey.getByRole("combobox")).toHaveCount(10);
  for (const select of await survey.getByRole("combobox").all())
    await select.selectOption("3");
  await page.getByText("Enviar questionário").click();
  await expect(page.getByText(/50 de 100 pontos/)).toBeVisible();
  expect(errors).toEqual([]);
});

test("Tutorial por perfil e resposta inteiramente local", async ({ page }) => {
  await page.goto("/");
  await page.getByText("Portal do paciente").click();
  await page.getByRole("button", { name: "Ver tutorial e assistente" }).click();
  const dialog = page.getByRole("dialog");
  await expect(dialog).toBeVisible();
  const requests: string[] = [];
  page.on("request", (r) => requests.push(r.url()));
  await dialog.getByRole("textbox").fill("O que é uma decisão?");
  await dialog.getByText("Perguntar").click();
  await expect(dialog.getByText(/não comprova/)).toBeVisible();
  expect(requests).toEqual([]);
  await dialog.getByText("Próxima").click();
  await dialog.getByText("Abrir página").click();
  await expect(
    page.getByRole("heading", { name: "Meus processos" }),
  ).toBeVisible();
  await expect(page.getByText("Ouvir resumo")).toHaveCount(3);
});

test("Quartis e custo acumulado no celular", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 900 });
  await page.goto("/");
  await page.getByText("Portal do gestor").click();
  await page.getByRole("button", { name: "Custos", exact: true }).click();
  await expect(
    page.getByRole("columnheader", { name: "Mediana" }),
  ).toBeVisible();
  await expect(page.locator("tbody tr")).toHaveCount(3);
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBeTruthy();
  await expect(page.locator(".barlayer path").first()).toBeVisible();
  await page.getByRole("table").scrollIntoViewIfNeeded();
  await page.screenshot({ path: "/tmp/custos390.png" });
  await page.getByRole("button", { name: "Pacientes", exact: true }).click();
  await expect(page.getByText(/Idade média de 33,5/)).toBeVisible();
  await expect(
    page.getByRole("table", { name: /Faixas de custo/ }).locator("tbody tr"),
  ).toHaveCount(2);
  await expect(
    page.getByRole("cell", { name: "25", exact: true }),
  ).toBeVisible();
  await expect(
    page.getByRole("cell", { name: "5", exact: true }),
  ).toBeVisible();
});

test("Exporta apenas o recorte publicável", async ({ page }) => {
  await page.goto("/");
  await page.getByText("Portal do gestor").click();
  await page
    .getByRole("combobox", { name: "Demanda", exact: true })
    .selectOption("Exame");
  await page.getByText("Aplicar filtros").click();
  await expect(page.getByText("30", { exact: true }).first()).toBeVisible();
  await page.getByText("Base analítica protegida").click();
  await expect(page.locator("tbody tr")).toHaveCount(1);
  await expect(
    page.getByRole("cell", { name: "PE", exact: true }),
  ).toBeVisible();
  await expect(
    page.getByRole("cell", { name: "Exames", exact: true }),
  ).toBeVisible();
  const download = page.waitForEvent("download");
  await page.getByText("Baixar Excel protegido").click();
  const file = await download;
  expect(file.suggestedFilename()).toBe("dashjus_protegido.xlsx");
  expect(file.url()).toContain("demand=Exame");
});

test("Território e perfil no celular", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await page.getByText("Portal do gestor").click();
  for (const [name, title] of [
    ["Geografia", "Geografia do recorte"],
    ["Pacientes", "Perfil socioassistencial"],
  ]) {
    await page.getByRole("button", { name, exact: true }).click();
    const section = page
      .locator("article")
      .filter({ has: page.getByRole("heading", { name: title }) });
    await expect(section).toBeVisible();
    if (name === "Pacientes") {
      await expect(
        section.getByRole("row", { name: /SUS exclusivo/ }),
      ).toContainText("60%");
      await expect(
        section.getByRole("row", { name: /Doença rara/ }),
      ).toContainText("Indisponível");
    } else {
      await expect(section).toContainText("Vila Aurora (PE) · Nordeste");
      await expect(section).toContainText("8.853,75");
    }
    await expect(page.locator(".js-plotly-plot")).toHaveCount(2);
    await section.evaluate((el) =>
      el.scrollIntoView({ block: "center", behavior: "instant" }),
    );
    await section.screenshot({
      path: "/tmp/" + name + ".png",
      animations: "disabled",
    });
    const region = section.getByRole("region");
    if (
      name === "Geografia" ||
      (await region.evaluate((el) => el.scrollWidth > el.clientWidth))
    ) {
      await expect(region).toHaveAttribute("tabindex", "0");
      await region.focus();
      await expect(region).toBeFocused();
      const stopped = region.evaluate(
        (el) =>
          new Promise<void>((resolve) =>
            el.addEventListener("scrollend", () => resolve(), { once: true }),
          ),
      );
      await page.keyboard.press("ArrowRight");
      await expect
        .poll(() => region.evaluate((el) => el.scrollLeft))
        .toBeGreaterThan(0);
      await stopped;
      await region.evaluate((el) => (el.scrollLeft = 0));
      await expect.poll(() => region.evaluate((el) => el.scrollLeft)).toBe(0);
    } else {
      await expect(region).not.toHaveAttribute("tabindex");
    }
    expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
  }
});

test("Mapa local e privacidade das condições clínicas", async ({ page }) => {
  const external: string[] = [];
  page.on("request", (request) => {
    const url = new URL(request.url());
    if (url.protocol.startsWith("http") && url.hostname !== "127.0.0.1")
      external.push(url.hostname);
  });
  await page.goto("/");
  await page.getByText("Portal do gestor").click();
  await page.getByRole("button", { name: "Geografia", exact: true }).click();
  const map = page.getByRole("img", {
    name: "Mapa do Brasil com destaque para PE",
  });
  await expect(map.locator("path")).toHaveCount(27);
  await expect(map.locator('path[fill="#075c70"]')).toHaveAttribute(
    "data-uf",
    "PE",
  );
  await expect(page.locator(".js-plotly-plot")).toHaveCount(2);
  await page
    .locator(".uf-map")
    .evaluate((el) =>
      el.scrollIntoView({ behavior: "instant", block: "center" }),
    );
  await page
    .locator(".uf-map")
    .screenshot({ path: "/tmp/uf12.png", animations: "disabled" });
  await page.getByRole("button", { name: "Pacientes", exact: true }).click();
  const panel = page
    .locator("article")
    .filter({ hasText: "Condições clínicas mais frequentes" });
  await expect(panel.getByRole("listitem")).toHaveCount(2);
  await expect(panel.getByRole("listitem").first()).toContainText(
    "12 pacientes",
  );
  await expect(page.locator(".js-plotly-plot")).toHaveCount(2);
  await panel.evaluate((el) =>
    el.scrollIntoView({ behavior: "instant", block: "center" }),
  );
  await panel.screenshot({
    path: "/tmp/clinical12.png",
    animations: "disabled",
  });
  await page
    .getByRole("combobox", { name: "Demanda", exact: true })
    .selectOption("Exame");
  await page.getByText("Aplicar filtros").click();
  await expect(panel).toContainText("Limpe os filtros");
  await expect(panel.getByRole("listitem")).toHaveCount(0);
  await page.getByRole("button", { name: /Limpar/ }).click();
  await expect(panel.getByRole("listitem")).toHaveCount(2);
  expect(external).toEqual([]);
});

test("Consulta municipal sob demanda e paginada no celular", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 900 });
  const requests: string[] = [];
  page.on("request", (r) => {
    if (r.url().includes("/api/cases/search")) requests.push(r.url());
  });
  await page.goto("/");
  await page.getByText("Portal do gestor").click();
  await expect(
    page.getByRole("heading", { name: "Tipos de demanda" }),
  ).toBeVisible();
  expect(requests).toEqual([]);
  await page.getByRole("button", { name: "Processos", exact: true }).click();
  await expect(page.getByText("Página 1 de 9")).toBeVisible();
  const cases = page.locator("article");
  await expect(cases).toHaveCount(10);
  const title = await cases.first().getByRole("heading").innerText();
  await page.getByRole("button", { name: "Próxima", exact: true }).click();
  await expect(page.getByText("Página 2 de 9")).toBeVisible();
  await expect(cases).toHaveCount(10);
  await expect(cases.first().getByRole("heading")).not.toHaveText(title);
  await page
    .getByRole("searchbox")
    .evaluate((el) =>
      el.scrollIntoView({ block: "start", behavior: "instant" }),
    );
  await page.screenshot({ path: "/tmp/cases16.png", animations: "disabled" });
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBeTruthy();
  expect(
    (await new AxeBuilder({ page }).analyze()).violations.map((v) => v.id),
  ).toEqual([]);
  expect(title).toContain("Processo #1 ·");
  const order = page.getByLabel("Ordenar por");
  await order.selectOption("recent");
  await expect(page.getByText("Página 1 de 9")).toBeVisible();
  await expect(cases.first().getByRole("heading")).not.toHaveText(title);
  await order.selectOption("number");
  await expect(cases.first().getByRole("heading")).toHaveText(title);
  await page.getByRole("searchbox").fill("sentenca");
  await expect(cases.first()).toContainText(/sentença/i);
  await expect(cases.first()).toContainText("Última movimentação");
  await page
    .getByRole("searchbox")
    .evaluate((el) =>
      el.scrollIntoView({ block: "center", behavior: "instant" }),
    );
  await page.screenshot({ path: "/tmp/search16.png", animations: "disabled" });
  await page.getByRole("searchbox").fill("#31");
  await expect(page.getByText("0 processos", { exact: true })).toBeVisible();
  await expect(cases).toHaveCount(0);
  await page.getByRole("searchbox").fill("Exame");
  await expect(page.getByText("Página 1 de 3")).toBeVisible();
  await page.getByRole("searchbox").fill("#121");
  await expect(cases).toHaveCount(1);
  await expect(cases.first()).toContainText("Processo #121");
  await page
    .getByRole("button", { name: "Ajuda e feedback", exact: true })
    .click();
  await page.getByLabel("Processo vinculado").fill("121");
  await expect(page.locator("#case-options option")).toHaveCount(1);
  await expect(page.locator("#case-options option")).toHaveAttribute(
    "value",
    "121",
  );
  expect(
    requests.every((url) => url.endsWith("/api/cases/search")),
  ).toBeTruthy();
});

test("Menu móvel completo com teclado e retorno à página escolhida", async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 740 });
  await page.goto("/");
  await page.getByText("Portal do gestor").click();
  const menu = page.getByRole("button", { name: "Menu de páginas" });
  const nav = page.getByRole("navigation", { name: "Páginas do portal" });
  await menu.focus();
  await page.keyboard.press("Enter");
  await expect(menu).toHaveAttribute("aria-expanded", "true");
  await expect(nav.getByRole("button")).toHaveCount(11);
  expect(
    await nav.evaluate((el) => el.scrollWidth <= el.clientWidth),
  ).toBeTruthy();
  await page.keyboard.press("Tab");
  await expect(nav.getByRole("button").first()).toBeFocused();
  await page.keyboard.press("Escape");
  await expect(menu).toBeFocused();
  await expect(menu).toHaveAttribute("aria-expanded", "false");
  await menu.click();
  await page.screenshot({ path: "/tmp/menu18.png", animations: "disabled" });
  await nav.getByRole("button", { name: "Ajuda e feedback" }).click();
  await expect(menu).toHaveAttribute("aria-expanded", "false");
  await expect(nav.locator('[aria-current="page"]')).toBeInViewport({
    ratio: 0.99,
  });
  await expect(nav.locator('[aria-current="page"]')).toHaveText(
    "Ajuda e feedback",
  );
  await page.getByRole("button", { name: "Ampliar texto" }).click();
  await menu.click();
  expect(
    await page
      .locator("aside .brand")
      .evaluate(
        (el) =>
          el.getBoundingClientRect().right <=
          document.querySelector("aside > button")!.getBoundingClientRect()
            .left,
      ),
  ).toBeTruthy();
  expect(
    await nav.evaluate((el) => el.scrollWidth <= el.clientWidth),
  ).toBeTruthy();
  await page.screenshot({
    path: "/tmp/menu18large.png",
    animations: "disabled",
  });
  expect(
    (await new AxeBuilder({ page }).include("aside").analyze()).violations.map(
      (v) => v.id,
    ),
  ).toEqual([]);
});
