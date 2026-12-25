import { BatchHistory } from "./BatchHistory";
import { sessionDeadline, RateLimitError } from "./client";
import { useState } from "react";
export function Import({
  admin,
  reload,
}: {
  admin: boolean;
  reload: () => void;
}) {
  const [version, refresh] = useState(0);
  const [message, set] = useState("");
  const [busy, pending] = useState(false);
  return (
    <section>
      <h2>Importação de demonstração</h2>
      <p>
        Use somente o{" "}
        <a href="/api/imports/template">modelo sintético de Excel</a>. Não
        inclua identificadores reais. O lote inteiro será recusado se houver
        dados inválidos ou números de processo já cadastrados.
      </p>
      <p>
        Os processos aceitos ficam disponíveis para consulta individual. O
        painel e as exportações são atualizados quando os novos registros da
        mesma demanda e mês de ajuizamento reúnem pelo menos cinco pessoas
        distintas no município.
      </p>
      <form
        onSubmit={async (e) => {
          e.preventDefault();
          const f = new FormData(e.currentTarget).get("file");
          if (!(f instanceof File) || !f.size || f.size > 4000000) {
            set("Escolha um arquivo de até 4 MB.");
            return;
          }
          pending(true);
          try {
            const r = await fetch("/api/imports", {
              method: "POST",
              body: f,
              headers: {
                "Content-Type":
                  "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                "X-Dashjus": "1",
              },
            });
            if (r.status === 401) {
              window.dispatchEvent(new Event("session-ended"));
              return;
            }
            if (r.status === 429) {
              set(new RateLimitError(r).message);
              return;
            }
            if ([201, 403, 409, 422].includes(r.status)) refresh((v) => v + 1);
            if (!r.ok) {
              set(
                r.status === 409
                  ? "Lote rejeitado por duplicidade."
                  : "Lote rejeitado. Confira o modelo e o vínculo com o município.",
              );
              return;
            }
            sessionDeadline(r);
            const count = (await r.json()).inserted;
            reload();
            set(
              "Registros importados: " +
                count +
                ". Atualize a página para recarregar as listas.",
            );
          } catch {
            set("Falha de conexão. Confira a importação antes de repetir.");
          } finally {
            pending(false);
          }
        }}
      >
        <label>
          Planilha sintética
          <input type="file" accept=".xlsx" name="file" required />
        </label>
        <button disabled={busy}>Importar lote</button>
      </form>
      <output>{message}</output>
      <BatchHistory key={version} admin={admin} />
    </section>
  );
}
