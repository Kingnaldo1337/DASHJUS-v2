import { useCaseSearch } from "./useCaseSearch";
import { useEffect, useState } from "react";
import { GLOSSARY, SUS_QUESTIONS } from "./content";
import { api, type Profile } from "./client";
type Ticket = {
  id: number;
  status: string;
  description: string;
  category: string;
  response: string;
  claim_id: number | null;
};
export function Support({ profile }: { profile: Profile }) {
  const [number, setNumber] = useState("");
  const suggestions = useCaseSearch(
    "ids",
    profile.role === "gestor" && !!number,
    "#" + number,
  );
  const [items, set] = useState<Ticket[]>([]);
  const [message, notify] = useState("");
  const [score, result] = useState<number>();
  const [libras, enable] = useState(false);
  function refresh() {
    api("tickets")
      .then(set)
      .catch((e) => notify(e.message));
  }
  useEffect(refresh, []);
  return (
    <>
      <article>
        <h2>Glossário cidadão</h2>
        {Object.entries(GLOSSARY).map(([k, v]) => (
          <details key={k}>
            <summary>{k}</summary>
            <p>{v}</p>
          </details>
        ))}
        <h2>Ajuda em Libras</h2>
        <p>
          Ative para carregar o widget externo do governo em uma área isolada
          com o glossário público. O serviço receberá informações de conexão,
          como o endereço IP.
        </p>
        <button onClick={() => enable(!libras)}>
          {libras ? "Fechar VLibras" : "Ativar VLibras"}
        </button>
        {libras && (
          <iframe
            title="Glossário com VLibras"
            sandbox="allow-scripts"
            referrerPolicy="no-referrer"
            src="/libras.html"
          />
        )}
      </article>
      <article>
        <h2>Relatar um problema ou enviar sugestão</h2>
        <p>
          Use apenas exemplos fictícios. Não inclua dados pessoais ou de saúde.
        </p>
        <form
          className="report"
          onSubmit={(e) => {
            e.preventDefault();
            const form = e.currentTarget;
            const f = new FormData(form);
            api("tickets", {
              ...Object.fromEntries(f),
              claim_id: Number(f.get("claim_id")) || null,
            })
              .then(() => {
                form.reset();
                setNumber("");
                refresh();
                notify("Relato recebido.");
              })
              .catch((e) => notify(e.message));
          }}
        >
          <label>
            Categoria
            <select name="category">
              {[
                "Erro nos dados",
                "Problema de acesso",
                "Sugestão",
                "Acessibilidade",
                "Outro",
              ].map((x) => (
                <option key={x}>{x}</option>
              ))}
            </select>
          </label>
          <label>
            Processo vinculado
            {profile.role === "gestor" ? (
              <>
                <input
                  type="text"
                  name="claim_id"
                  value={number}
                  onChange={(e) => setNumber(e.target.value)}
                  inputMode="numeric"
                  pattern="[1-9][0-9]{0,5}"
                  maxLength={6}
                  list="case-options"
                  placeholder="Número do processo (opcional)"
                />
                <datalist id="case-options">
                  {suggestions?.data?.items.map((x) => (
                    <option key={x.id} value={x.id}>
                      Processo #{x.id}
                    </option>
                  ))}
                </datalist>
                {suggestions?.error && (
                  <span role="alert">{suggestions.error}</span>
                )}
              </>
            ) : (
              <select name="claim_id">
                <option value="">Nenhum</option>
                {profile.claims.map((x) => (
                  <option key={x.id} value={x.id}>
                    #{x.id}
                  </option>
                ))}
              </select>
            )}
          </label>
          <label>
            Descrição fictícia
            <textarea name="description" required maxLength={500} />
          </label>
          <button>Enviar relato</button>
        </form>
        <output>{message}</output>
        <h2>Relatos recentes</h2>
        {items.map((x) => (
          <details key={x.id}>
            <summary>
              #{x.id} · {x.category} · {x.status}
            </summary>
            <p>{x.description}</p>
            <p>{x.response}</p>
            {profile.role === "gestor" && (
              <form
                className="report"
                onSubmit={(e) => {
                  e.preventDefault();
                  api(
                    "tickets/" + x.id,
                    Object.fromEntries(new FormData(e.currentTarget)),
                  )
                    .then(() => {
                      notify("Resposta registrada.");
                      refresh();
                    })
                    .catch((e) => notify(e.message));
                }}
              >
                <label>
                  Situação
                  <select defaultValue={x.status} name="status">
                    {["Recebido", "Em análise", "Resolvido", "Planejado"].map(
                      (s) => (
                        <option key={s}>{s}</option>
                      ),
                    )}
                  </select>
                </label>
                <label>
                  Resposta fictícia
                  <textarea
                    required
                    maxLength={500}
                    name="response"
                    defaultValue={x.response}
                  />
                </label>
                <button>Registrar resposta</button>
              </form>
            )}
          </details>
        ))}
      </article>
      <article>
        <details>
          <summary>Questionário de usabilidade</summary>
          <p>
            Opcional. Escolha de 1 (discordo totalmente) a 5 (concordo
            totalmente). A adaptação não foi validada para pesquisa. Apenas o
            escore é armazenado nesta avaliação.
          </p>
          <form
            className="report"
            onSubmit={(e) => {
              e.preventDefault();
              api("usability", {
                answers: [...new FormData(e.currentTarget).values()].map(
                  Number,
                ),
              })
                .then((x) => result(x.score))
                .catch((e) => notify(e.message));
            }}
          >
            {SUS_QUESTIONS.map((q, i) => (
              <label key={q}>
                {i + 1}. {q}
                <select name={"q" + i} required>
                  <option value="">Selecione</option>
                  {[1, 2, 3, 4, 5].map((n) => (
                    <option key={n}>{n}</option>
                  ))}
                </select>
              </label>
            ))}
            <button>Enviar questionário</button>
          </form>
          {score !== undefined && (
            <output>Escore de usabilidade · {score} de 100 pontos</output>
          )}
        </details>
      </article>
    </>
  );
}
