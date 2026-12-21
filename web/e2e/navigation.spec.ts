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
  }
  for (const name of ["Processos", "Andamento"]) {
    await page.getByRole("button", { name, exact: true }).click();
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
