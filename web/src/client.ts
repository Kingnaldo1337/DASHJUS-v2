export function sessionDeadline(response: Response) {
  const deadline = response.headers.get("X-Session-Deadline");
  if (deadline)
    window.dispatchEvent(
      new CustomEvent("session-deadline", { detail: Date.parse(deadline) }),
    );
}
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
  if (r.status === 429) throw Error("Aguarde cinco minutos e tente novamente.");
  if (r.status === 401 && ["login", "enroll"].includes(path))
    throw Error("Credenciais ou código inválidos.");
  if (r.status === 401 && path !== "home")
    window.dispatchEvent(new Event("session-ended"));
  if (r.status === 401) throw Error("Sessão encerrada. Entre novamente.");
  if (!r.ok)
    throw Error("Não foi possível concluir a consulta. Verifique os filtros.");
  sessionDeadline(r);
  return r.json();
}
export type Claim = {
  id: number;
  filed: string;
  outcome: string;
  court: string;
  judicial_stage: string;
  health_stage: string;
  notice: string | null;
  decision: string | null;
  next: string;
  deadline: string | null;
  late: boolean;
  health: string;
  item: string;
  urgent: boolean;
  injunction: boolean;
};
export type Profile = {
  expires: string;
  deadline: string;
  city: string;
  role: string;
  claims: Claim[];
};
export const money = (n: number) =>
  Number(n).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
