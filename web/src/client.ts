export async function api(path: string, body?: object) {
  const r = await fetch(
    "/api/" + path,
    body
      ? {
          method: "POST",
          headers: { "Content-Type": "application/json", "X-Dashjus": "1" },
          body: JSON.stringify(body),
        }
      : {},
  );
  if (r.status === 401) throw Error("Sessão encerrada. Entre novamente.");
  if (!r.ok)
    throw Error("Não foi possível concluir a consulta. Verifique os filtros.");
  return r.json();
}
export type Claim = {
  id: number;
  filed: string;
  outcome: string;
  health: string;
  item: string;
  urgent: boolean;
  injunction: boolean;
};
export type Profile = { city: string; role: string; claims: Claim[] };
export const money = (n: number) =>
  Number(n).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
