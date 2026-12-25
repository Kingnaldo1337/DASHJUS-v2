export function sessionDeadline(response: Response) {
  const deadline = response.headers.get("X-Session-Deadline");
  if (deadline)
    window.dispatchEvent(
      new CustomEvent("session-deadline", { detail: Date.parse(deadline) }),
    );
}
export class RateLimitError extends Error {
  constructor(response: Response) {
    const seconds = Number(response.headers.get("Retry-After"));
    const minutes =
      Number.isInteger(seconds) && seconds > 0 && seconds <= 300
        ? Math.ceil(seconds / 60)
        : 5;
    super(
      `Limite atingido. Aguarde ${minutes} ${minutes === 1 ? "minuto" : "minutos"} e tente novamente.`,
    );
  }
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
  if (r.status === 429) throw new RateLimitError(r);
  if (r.status === 401 && ["login", "enroll"].includes(path))
    throw Error("Credenciais ou código inválidos.");
  if (r.status === 401 && path !== "home")
    window.dispatchEvent(new Event("session-ended"));
  if (r.status === 401) throw Error("Sessão encerrada. Entre novamente.");
  if (r.status === 409 && path === "municipality/review")
    throw Error(
      "Outra sessão alterou o planejamento. Reabra a Gestão interna para conferir a versão atual.",
    );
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
  phase: string;
  last: string;
  judicial_stage: string;
  health_stage: string;
  notice: string | null;
  decision: string | null;
  judicial_next: string;
  health_next: string;
  health_forecast: string;
  started: boolean;
  next_stage: string;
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
