import { useState } from "react";
import { api, RateLimitError } from "./client";

export type Plan = {
  team: string;
  days: number;
  version: number;
  imported_at: string | null;
  due: string | null;
  reference: string;
};

function civilDate(value: string) {
  return value.split("-").reverse().join("/");
}

export function ReviewPlan({
  plan,
  editable,
  reload,
}: {
  plan: Plan;
  editable: boolean;
  reload: () => void;
}) {
  const [message, set] = useState("");
  const [saving, pending] = useState(false);
  return (
    <section aria-label="Planejamento municipal" className="review-plan">
      <h2>Planejamento da conferência</h2>
      <p>
        {plan.team} ·{" "}
        {plan.days === 0
          ? "Sem periodicidade"
          : plan.days === 1
            ? "Revisão diária"
            : `A cada ${plan.days} dias`}
      </p>
      {plan.imported_at ? (
        <p>
          Último lote aceito em{" "}
          {new Date(plan.imported_at).toLocaleString("pt-BR", {
            timeZone: "America/Fortaleza",
          })}{" "}
          (Fortaleza).
        </p>
      ) : (
        <p>Ainda não há lote aceito no histórico municipal.</p>
      )}
      {plan.due && (
        <p>
          <strong>Próxima revisão em {civilDate(plan.due)}</strong>
        </p>
      )}
      <p>
        Referência dos cálculos e prazos judiciais · {civilDate(plan.reference)}
      </p>
      {editable && (
        <details>
          <summary>Configurar revisão</summary>
          <p>
            O intervalo começa na data do último lote aceito. Use zero para
            desativar o planejamento. A configuração não executa importações.
          </p>
          <form
            key={plan.version}
            onSubmit={async (e) => {
              e.preventDefault();
              const values = new FormData(e.currentTarget);
              pending(true);
              set("");
              try {
                await api("municipality/review", {
                  team: values.get("team"),
                  days: Number(values.get("days")),
                  version: plan.version,
                });
                set("Planejamento salvo.");
                reload();
              } catch (err) {
                set(
                  err instanceof RateLimitError
                    ? err.message
                    : err instanceof Error
                      ? err.message
                      : "Falha ao salvar.",
                );
              } finally {
                pending(false);
              }
            }}
          >
            <label>
              Equipe responsável
              <select defaultValue={plan.team} name="team">
                <option>Equipe gestora</option>
                <option>Vigilância em saúde</option>
                <option>Assistência farmacêutica</option>
              </select>
            </label>
            <label>
              Intervalo em dias
              <input
                name="days"
                required
                type="number"
                min={0}
                max={365}
                step={1}
                defaultValue={plan.days}
              />
            </label>
            <button disabled={saving}>Salvar planejamento</button>
          </form>
          <output>{message}</output>
        </details>
      )}
    </section>
  );
}
