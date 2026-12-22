import { useEffect, useState } from "react";
import { api, RateLimitError } from "./client";

const labels = {
  accepted: "Importado",
  invalid: "Planilha inválida",
  duplicate: "Processo duplicado",
  scope: "Vínculo inválido",
};
type Batch = {
  id: string;
  created_at: string;
  status: keyof typeof labels;
  inserted: number;
  own: boolean;
  reviewed_at: string | null;
  note: string | null;
};
type Page = { items: Batch[]; more: boolean };

const formatter = new Intl.DateTimeFormat("pt-BR", {
  dateStyle: "short",
  timeStyle: "medium",
  timeZone: "America/Fortaleza",
});

function Review({ batch, refresh }: { batch: Batch; refresh: () => void }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  return (
    <details>
      <summary>
        {batch.reviewed_at ? "Nova conferência" : "Conferir lote"}
      </summary>
      <form
        className="report"
        onSubmit={async (e) => {
          e.preventDefault();
          const form = new FormData(e.currentTarget);
          const note = String(form.get("note") ?? "").trim();
          if (note.length < 10) {
            setError("Descreva a conferência em pelo menos 10 caracteres.");
            return;
          }
          setBusy(true);
          setError("");
          try {
            await api(`imports/${batch.id}/reviews`, {
              note,
              confirmed: form.has("confirmed"),
            });
            refresh();
          } catch (err) {
            setError(
              err instanceof RateLimitError
                ? err.message
                : "Não foi possível registrar a conferência. Atualize o histórico antes de repetir.",
            );
          } finally {
            setBusy(false);
          }
        }}
      >
        <label>
          Resultado da conferência
          <textarea
            name="note"
            required
            minLength={10}
            maxLength={2000}
            rows={3}
          />
        </label>
        <small>
          Use de 10 a 2.000 caracteres. Não inclua dados pessoais ou clínicos.
        </small>
        <label className="review-check">
          <input type="checkbox" name="confirmed" required />
          Conferi a origem, o período, a quantidade de registros e uma amostra
          dos dados.
        </label>
        <button disabled={busy}>Registrar conferência</button>
        {error && <p role="alert">{error}</p>}
      </form>
    </details>
  );
}

export function BatchHistory({ admin }: { admin: boolean }) {
  const [cursors, setCursors] = useState<string[]>([]);
  const [version, reload] = useState(0);
  const [page, setPage] = useState<Page>();
  const [error, setError] = useState("");
  const [message, notify] = useState("");
  const cursor = cursors.at(-1);
  useEffect(() => {
    let active = true;
    api("imports/history" + (cursor ? "?before=" + cursor : ""))
      .then((data) => {
        if (active) setPage(data);
      })
      .catch((err) => {
        if (active)
          setError(
            err instanceof RateLimitError
              ? err.message
              : "Histórico indisponível. Verifique sua permissão de importação.",
          );
      });
    return () => {
      active = false;
    };
  }, [cursor, version]);
  function load(next: string[], status = "") {
    setPage(undefined);
    setError("");
    notify(status);
    setCursors(next);
    reload((v) => v + 1);
  }
  return (
    <section aria-label="Histórico de importações" className="batch-history">
      <h3>Histórico de importações</h3>
      <p>
        {admin ? "Lotes do município" : "Seus envios"} · Horário de Fortaleza
      </p>
      <button className="sub" onClick={() => load([])}>
        Atualizar histórico
      </button>
      <output>{message}</output>
      {error ? (
        <p role="alert">{error}</p>
      ) : !page ? (
        <p>Carregando lotes…</p>
      ) : page.items.length === 0 ? (
        <p>Nenhum lote registrado.</p>
      ) : (
        <ol>
          {page.items.map((batch) => (
            <li key={batch.id}>
              <div className="batch-header">
                <strong>{labels[batch.status]}</strong>
                <time dateTime={batch.created_at}>
                  {formatter.format(new Date(batch.created_at))}
                </time>
              </div>
              <p>
                Lote {batch.id.slice(0, 8)} ·{" "}
                {batch.own ? "Seu envio" : "Equipe municipal"} ·{" "}
                {batch.inserted === 1
                  ? "1 registro importado"
                  : batch.inserted + " registros importados"}
              </p>
              {batch.status === "accepted" && (
                <>
                  {batch.reviewed_at ? (
                    <>
                      <p>
                        Conferido em{" "}
                        {formatter.format(new Date(batch.reviewed_at))}
                      </p>
                      {batch.note && (
                        <p className="review-note">{batch.note}</p>
                      )}
                    </>
                  ) : (
                    <p>Conferência pendente</p>
                  )}
                  {admin && (
                    <Review
                      batch={batch}
                      refresh={() => load(cursors, "Conferência registrada.")}
                    />
                  )}
                </>
              )}
            </li>
          ))}
        </ol>
      )}
      {cursors.length > 0 && (
        <button className="sub" onClick={() => load(cursors.slice(0, -1))}>
          Lotes mais recentes
        </button>
      )}
      {page?.more && (
        <button
          className="sub"
          onClick={() =>
            load([...cursors, page.items[page.items.length - 1].id])
          }
        >
          Lotes anteriores
        </button>
      )}
    </section>
  );
}
