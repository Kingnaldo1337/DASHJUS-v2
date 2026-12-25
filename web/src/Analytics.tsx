import { useState, useEffect, useRef } from "react";
import states from "./ufs.json";
import { api, money } from "./client";
import { Files, Users, Wallet, Clock, Scale } from "lucide-react";
// Só inserir na ordem de tabulação quando houver colunas fora da tela.
function observeOverflow(node: HTMLElement | null) {
  if (!node) return;
  let frame = 0;
  const observer = new ResizeObserver(() => {
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(() => {
      if (node.scrollWidth > node.clientWidth) node.tabIndex = 0;
      else node.removeAttribute("tabindex");
    });
  });
  observer.observe(node);
  observer.observe(node.querySelector("table")!);
  return () => {
    cancelAnimationFrame(frame);
    observer.disconnect();
  };
}

type Series = Record<string, number>;
const profileLabels = {
  sex: "Sexo feminino",
  sus_only: "SUS exclusivo",
  disability: "Pessoa com deficiência",
  rare: "Doença rara",
  low_income: "Renda até 1 salário mínimo",
};
type Stats = {
  profileRestricted?: boolean;
  social: Record<keyof typeof profileLabels, number | null>;
  sex: Series;
  clinical: Series | null;
  territory: { name: string; uf: string | null; region: string | null };
  export: {
    restricted?: boolean;
    headers: string[];
    rows: (string | number)[][];
  };
  pharmacy: null | {
    total: number;
    annual: number;
    claimValue: number;
    minPrice: number;
    maxPrice: number;
    rename: number | null;
    protocol: Series;
    dispensing: Series;
  };
  started: number | null;
  late: number | null;
  continuous: number | null;
  avoidable: number | null;
  available: number | null;
  causes: Series;
  actions: Record<string, string>;
  justiceStages: Series;
  careStages: Series;
  idade_media: number;
  patientCosts: Record<string, { people: number; cost: number }>;
  quartiles: Record<
    string,
    { values: number[]; people: number; cases: number }
  >;
  total: number;
  pacientes: number;
  custo: number;
  tempo: number;
  procedencia_parcial: number | null;
  procedencia: number | null;
  ticket: number;
  suppressed: string[];
  julgados: number | null;
  pendentes: number | null;
  acordos: number | null;
  urgentes: number | null;
  liminar: number | null;
  protected?: boolean;
  periodRestricted?: boolean;
  ageRestricted?: boolean;
  months: Series;
  items: Series;
  demands: Series;
  demandCost: Series;
  ages: Series;
  courts: Series;
  components: Series;
  geography: Series;
  monthlyCost: Series;
  results: Series;
};
function Plot({
  title,
  series,
  line = false,
}: {
  title: string;
  series: Series;
  line?: boolean;
}) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const node = ref.current;
    if (!node) return;
    let active = true;
    let cleanup = () => {};
    import("plotly.js-basic-dist-min").then(({ default: p }) => {
      if (!active) return;
      p.newPlot(
        node,
        [
          {
            x: line ? Object.keys(series) : Object.values(series),
            y: line ? Object.values(series) : Object.keys(series),
            orientation: line ? "v" : "h",
            type: line ? "scatter" : "bar",
            mode: "lines+markers",
            fill: line ? "tozeroy" : undefined,
            fillcolor: "#e0f4f4",
            marker: { color: line ? "#146cca" : "#087f8c", size: 8 },
            line: { width: 3 },
          },
        ],
        {
          height: 255,
          margin: { l: 36, r: 18, t: 16, b: 75 },
          font: { family: "Segoe UI, sans-serif", color: "#405777" },
          xaxis: { type: line ? "category" : "linear", automargin: true },
          yaxis: {
            type: line ? "linear" : "category",
            automargin: true,
            rangemode: "tozero",
            gridcolor: "#e4edf3",
            zeroline: false,
          },
        },
        { displayModeBar: false, responsive: true },
      );
      cleanup = () => p.purge(node);
    });
    return () => {
      active = false;
      cleanup();
    };
  }, [series, line]);
  return (
    <article>
      <h2>{title}</h2>
      {Object.keys(series).length ? (
        <>
          <div aria-hidden ref={ref} />
          <details>
            <summary>Ver valores</summary>
            {Object.entries(series).map(([k, v]) => (
              <p key={k}>
                {k} · {v}
              </p>
            ))}
          </details>
        </>
      ) : (
        <p>Sem grupos publicáveis</p>
      )}
    </article>
  );
}
export function monthBoundary(month: string, end: boolean) {
  const date = new Date(month + "-01T00:00:00Z");
  if (end) date.setUTCMonth(date.getUTCMonth() + 1, 0);
  return date.toISOString().slice(0, 10);
}

export function Analytics({
  page,
  locked = false,
}: {
  page: string;
  locked?: boolean;
}) {
  const monthAttrs = locked
    ? {
        min: "0001-01",
        max: "9999-12",
        pattern: "[0-9]{4}-(0[1-9]|1[0-2])",
        placeholder: "AAAA-MM",
        "aria-describedby": "month-help",
      }
    : {};
  const [query, setQuery] = useState(
    page === "Medicamentos" ? "demand=Medicamento" : "",
  );
  const [data, update] = useState<Stats>();
  const [error, fail] = useState("");
  function set(next: string) {
    if (next === query) return;
    update(undefined);
    fail("");
    setQuery(next);
  }
  useEffect(() => {
    let active = true;
    api("metrics?" + query)
      .then((x) => active && update(x))
      .catch((e) => active && fail(e.message));
    return () => {
      active = false;
    };
  }, [query]);
  return (
    <>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          const q = new URLSearchParams();
          new FormData(e.currentTarget).forEach((v, k) => {
            if (!v) return;
            const value = String(v);
            q.append(
              k,
              locked && (k === "start" || k === "end")
                ? monthBoundary(value, k === "end")
                : value,
            );
          });
          const minAge = q.get("min_age");
          const maxAge = q.get("max_age");
          if (locked && minAge && maxAge && Number(minAge) > Number(maxAge)) {
            const max = e.currentTarget.elements.namedItem(
              "max_age",
            ) as HTMLSelectElement;
            max.setCustomValidity(
              "A idade máxima deve ser maior que a mínima.",
            );
            max.reportValidity();
            max.setCustomValidity("");
            return;
          }
          set(q.toString());
        }}
        onReset={() => set(page === "Medicamentos" ? "demand=Medicamento" : "")}
      >
        <label>
          {locked ? "Mês inicial" : "Início"}
          <input
            type={locked ? "month" : "date"}
            name="start"
            {...monthAttrs}
          />
        </label>
        <label>
          {locked ? "Mês final" : "Fim"}
          <input type={locked ? "month" : "date"} name="end" {...monthAttrs} />
        </label>
        <label>
          Demanda
          <select
            name="demand"
            defaultValue={page === "Medicamentos" ? "Medicamento" : ""}
          >
            <option value="">Todas</option>
            <option>Exame</option>
            <option>Cirurgia</option>
            <option>Medicamento</option>
          </select>
        </label>
        <button>Aplicar filtros</button>
        <button type="reset" className="sub">
          Limpar
        </button>
        {locked && (
          <small id="month-help">
            Escolha meses completos. Para proteger grupos pequenos, processos
            recém-importados podem ainda não aparecer nos indicadores.
          </small>
        )}
        <details className="extra">
          <summary>Filtros avançados</summary>
          <fieldset>
            <legend>Desfecho · escolha uma ou mais opções</legend>
            {[
              "Procedente",
              "Parcialmente procedente",
              "Improcedente",
              "Acordo",
              "Em andamento",
            ].map((x) => (
              <label key={x}>
                <input type="checkbox" name="outcome" value={x} />
                {x}
              </label>
            ))}
          </fieldset>
          <div className="filter-grid">
            {["urgent", "granted"].map((k) => (
              <label key={k}>
                {k === "urgent" ? "Pedido urgente" : "Liminar concedida"}
                <select name={k}>
                  <option value="">Todos</option>
                  <option value="true">Sim</option>
                  <option value="false">Não</option>
                </select>
              </label>
            ))}
            {(["min_age", "max_age"] as const).map((name) => (
              <label key={name}>
                {name === "min_age" ? "Idade mínima" : "Idade máxima"}
                {locked ? (
                  <select name={name} aria-describedby="age-help">
                    <option value="">Sem limite</option>
                    {Array.from(
                      { length: 12 },
                      (_, i) => i * 10 + (name === "min_age" ? 0 : 9),
                    ).map((age) => (
                      <option value={age} key={age}>
                        {age} anos
                      </option>
                    ))}
                  </select>
                ) : (
                  <input type="number" name={name} min="0" max="119" />
                )}
              </label>
            ))}
            {locked && (
              <small id="age-help">
                Use faixas completas de dez anos. Por exemplo, de 20 a 39 anos.
              </small>
            )}
            <label>
              Componente SUS
              <select name="component">
                <option value="">Todos</option>
                <option>CEAF</option>
                <option>Não incorporado</option>
              </select>
            </label>
            <label>
              Competência judicial
              <select name="court">
                <option value="">Todas</option>
                <option>Justiça Federal</option>
                <option>Justiça Estadual</option>
              </select>
            </label>
          </div>
        </details>
      </form>
      {error ? (
        <p role="alert">{error}</p>
      ) : !data ? (
        <p>Carregando…</p>
      ) : data.ageRestricted ? (
        <article>
          <p role="alert">
            Faixa etária protegida. A combinação de filtros pode revelar
            informações de grupos pequenos. Escolha outras faixas ou limpe os
            filtros.
          </p>
        </article>
      ) : data.periodRestricted ? (
        <article>
          <p role="alert">
            Período protegido. Para preservar a privacidade, não exibimos os
            valores deste período. Escolha outros meses ou limpe os filtros.
          </p>
        </article>
      ) : data.protected ? (
        <article>
          Recorte protegido. Grupos com menos de cinco pacientes e grupos que
          permitiriam deduzir seus valores ficam ocultos.
        </article>
      ) : (
        <>
          <Results d={data} page={page} />
          {page === "Visão Geral" && (
            <article>
              <details>
                <summary>Base analítica protegida</summary>
                {data.export.restricted ? (
                  <output>
                    Para exportar, limpe os filtros ou mantenha apenas o tipo de
                    demanda. Os demais filtros continuam aplicados aos gráficos.
                  </output>
                ) : (
                  <>
                    <p>
                      Dados agrupados por município, UF, natureza e tipo de
                      demanda, sem identificadores pessoais ou de processos. Os
                      arquivos seguem os filtros aplicados e a supressão de
                      grupos pequenos.
                    </p>
                    {data.export.rows.length ? (
                      <>
                        <section
                          className="table-wrap"
                          aria-label="Base analítica"
                          ref={observeOverflow}
                        >
                          <table>
                            <caption>Demandas publicáveis</caption>
                            <thead>
                              <tr>
                                {data.export.headers.map((h) => (
                                  <th key={h} scope="col">
                                    {h}
                                  </th>
                                ))}
                              </tr>
                            </thead>
                            <tbody>
                              {data.export.rows.map((row) => (
                                <tr key={row[1]}>
                                  {data.export.headers.map((h, i) => (
                                    <td key={h}>
                                      {i === 4 || i === 5
                                        ? money(Number(row[i]))
                                        : row[i].toLocaleString("pt-BR")}
                                    </td>
                                  ))}
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </section>
                        <p>
                          <a href={"/api/exports/csv?" + query}>
                            Baixar CSV protegido
                          </a>{" "}
                          ·{" "}
                          <a href={"/api/exports/xlsx?" + query}>
                            Baixar Excel protegido
                          </a>
                        </p>
                      </>
                    ) : (
                      <p>Nenhum grupo publicável.</p>
                    )}
                  </>
                )}
              </details>
            </article>
          )}
        </>
      )}
    </>
  );
}
function compact(n: number) {
  const divisor = n >= 1e6 ? 1e6 : n >= 1000 ? 1000 : 1;
  if (divisor === 1) return money(n);
  return (
    "R$ " +
    (n / divisor).toLocaleString("pt-BR", {
      minimumFractionDigits: 1,
      maximumFractionDigits: 1,
    }) +
    (divisor === 1000 ? " Mil" : " Mi")
  );
}
function Results({ d, page }: { d: Stats; page: string }) {
  if (page === "Medicamentos") {
    const med = d.pharmacy;
    if (!med)
      return (
        <article>Sem grupo de medicamentos publicável neste recorte.</article>
      );
    return (
      <>
        <article>
          <h2>Assistência farmacêutica</h2>
          <div className="secondary">
            <div>
              Demandas de medicamentos<strong>{med.total}</strong>
            </div>
            <div>
              Incorporados à RENAME
              <strong>
                {med.rename === null
                  ? "Suprimido"
                  : med.rename.toLocaleString("pt-BR", {
                      maximumFractionDigits: 1,
                    }) + "%"}
              </strong>
            </div>
            <div>
              Valor anual estimado<strong>{money(med.annual)}</strong>
            </div>
          </div>
          <p>
            A projeção de 12 meses não representa gasto executado. O valor
            estimado das causas é de {money(med.claimValue)}. Não some essas
            duas medidas.
          </p>
        </article>
        <div className="charts">
          <Plot
            title="Componente da assistência farmacêutica"
            series={d.components}
          />
          <Plot title="Protocolo clínico (PCDT)" series={med.protocol} />
          <Plot title="Dispensação administrativa" series={med.dispensing} />
          <Plot title="Competência judicial simulada" series={d.courts} />
        </div>
        <article>
          <h2>Estimativa por administração</h2>
          <p>
            De {money(med.minPrice)} a {money(med.maxPrice)}, considerando 12
            administrações anuais do item sintético. Valores ilustrativos, sem
            cotação oficial da CMED.
          </p>
          <p>
            O órgão que organiza a dispensação não determina automaticamente a
            competência judicial.
          </p>
        </article>
      </>
    );
  }
  if (page === "Andamento")
    return (
      <>
        <article>
          <h2>Andamento no recorte</h2>
          <div className="secondary">
            <div>
              Processos acompanhados<strong>{d.total}</strong>
            </div>
            <div>
              Cumprimento iniciado<strong>{d.started ?? "Suprimido"}</strong>
            </div>
            <div>
              Prazo vencido<strong>{d.late ?? "Suprimido"}</strong>
            </div>
            <div>
              Uso contínuo<strong>{d.continuous ?? "Suprimido"}</strong>
            </div>
          </div>
          <p>
            Referência de 31/12/2025. Uma decisão favorável não confirma o
            atendimento. Grupos pequenos ficam ocultos.
          </p>
        </article>
        <div className="charts">
          <Plot title="Etapas judiciais no recorte" series={d.justiceStages} />
          <Plot title="Cumprimento na rede de saúde" series={d.careStages} />
        </div>
      </>
    );
  const cards = [
    ["Total de Processos", d.total, Files],
    ["Pacientes Ativos", d.pacientes, Users],
    ["Custo Total", compact(d.custo), Wallet],
    ["Tempo Médio", Math.round(d.tempo) + " dias", Clock],
    [
      "Taxa de Procedência",
      d.suppressed.includes("procedencia")
        ? "Suprimido"
        : d.procedencia == null
          ? "Não se aplica"
          : d.procedencia.toFixed(1).replace(".", ",") + "%",
      Scale,
    ],
  ] as const;
  return (
    <>
      <div className="cards">
        {cards.map(([title, value, Icon], i) => (
          <article key={title}>
            <Icon size={20} />
            {title}
            <strong>{value}</strong>
            <small>
              {
                [
                  "Processos no recorte",
                  "Pessoas distintas",
                  money(d.custo),
                  "Média de tramitação",
                  "Procedentes ÷ julgados",
                ][i]
              }
            </small>
          </article>
        ))}
      </div>
      {page === "Competência" && (
        <article>
          Simulação didática de medicamentos. A competência judicial é distinta
          da responsabilidade pelo fornecimento. Para itens não incorporados, o
          cenário compara o valor anual a 210 salários mínimos do ano do
          ajuizamento. Em 2025, o limite era R$ 318.780,00. Requer revisão
          jurídica.
        </article>
      )}
      <article>
        <h2>Como interpretar os resultados</h2>
        <div className="secondary">
          <div>
            Parcialmente procedentes
            <strong>
              {d.suppressed.includes("procedencia_parcial")
                ? "Suprimido"
                : d.procedencia_parcial == null
                  ? "Não se aplica"
                  : d.procedencia_parcial.toLocaleString("pt-BR", {
                      maximumFractionDigits: 1,
                    }) + "%"}
            </strong>
          </div>
          <div>
            Pendentes de julgamento<strong>{d.pendentes ?? "Suprimido"}</strong>
          </div>
          <div>
            Acordos<strong>{d.acordos ?? "Suprimido"}</strong>
          </div>
        </div>
        <p>
          Julgados de mérito · {d.julgados ?? "Suprimido"}. Apenas os
          procedentes entram no numerador. Pendências e acordos ficam fora do
          cálculo. Uma decisão favorável não confirma a entrega.
        </p>
        <p>
          Ticket médio de {money(d.ticket)} · Pedidos urgentes ·{" "}
          {d.urgentes ?? "Suprimido"} · Taxa de liminares ·{" "}
          {d.liminar === null
            ? "Suprimido"
            : Number(d.liminar).toLocaleString("pt-BR", {
                maximumFractionDigits: 1,
              }) + "%"}
        </p>
        {d.suppressed.length > 0 && (
          <p>
            Indicadores que identificariam grupos de uma a quatro pessoas foram
            suprimidos.
          </p>
        )}
        <small>
          Grupos com menos de cinco pacientes ficam ocultos. Se houver apenas
          um, ocultamos também o menor grupo restante.
        </small>
      </article>{" "}
      <div className="charts">
        {page === "Pacientes" ? (
          <Plot title="Pacientes por década de idade" series={d.ages} />
        ) : page === "Geografia" ? (
          <Plot
            title="Processos por município autorizado"
            series={d.geography}
          />
        ) : page === "Competência" ? (
          <Plot title="Competência judicial simulada" series={d.courts} />
        ) : page === "Custos" ? (
          <Plot
            title="Custo estimado mensal (R$)"
            series={d.monthlyCost}
            line
          />
        ) : (
          <Plot title="Evolução mensal dos processos" series={d.months} line />
        )}
        {page === "Pacientes" ? (
          d.profileRestricted ? (
            <article>
              <h2>Distribuição por sexo</h2>
              <p>
                Disponível apenas na visão municipal completa. Limpe os filtros
                para consultar.
              </p>
            </article>
          ) : (
            <Plot title="Distribuição por sexo" series={d.sex} />
          )
        ) : page === "Geografia" ? (
          <Plot
            title="Processos por região"
            series={{ [d.territory.region ?? "Não informada"]: d.total }}
          />
        ) : page === "Custos" ? (
          <Plot title="Custo por tipo de demanda (R$)" series={d.demandCost} />
        ) : page === "Demandas" ? (
          <>
            <Plot title="Itens demandados" series={d.items} />
            <Plot
              title="Causas simuladas de judicialização"
              series={d.causes}
            />
            <article>
              <h2>Triagem administrativa</h2>
              <p>
                Processos potencialmente evitáveis{" "}
                <strong>
                  {d.avoidable == null
                    ? "Suprimido"
                    : d.avoidable +
                      " (" +
                      ((100 * d.avoidable) / d.total).toLocaleString("pt-BR", {
                        maximumFractionDigits: 1,
                      }) +
                      "%)"}
                </strong>
              </p>
              <p>
                Com disponibilidade administrativa{" "}
                <strong>{d.available ?? "Suprimido"}</strong>
              </p>
              <p>
                Hipóteses simuladas para revisão humana. A classificação não
                comprova que o processo poderia ter sido evitado.
              </p>
              <dl>
                {Object.entries(d.actions).map(([label, action]) => (
                  <div key={label}>
                    <dt>
                      <strong>{label}</strong>
                    </dt>
                    <dd>{action}</dd>
                  </div>
                ))}
              </dl>
            </article>
          </>
        ) : page === "Competência" ? (
          <Plot
            title="Componente da assistência farmacêutica"
            series={d.components}
          />
        ) : (
          <Plot title="Desfecho processual" series={d.results} />
        )}
      </div>
      {page === "Geografia" && (
        <article>
          <h2>Geografia do recorte</h2>
          {d.territory.uf && Object.hasOwn(states, d.territory.uf) && (
            <figure className="uf-map">
              <svg
                viewBox="0 0 430 410"
                role="img"
                aria-label={`Mapa do Brasil com destaque para ${d.territory.uf}`}
              >
                {Object.entries(states).map(([uf, path]) => (
                  <path
                    key={uf}
                    data-uf={uf}
                    d={path}
                    fillRule="evenodd"
                    stroke="#ffffff"
                    strokeWidth="1.4"
                    fill={uf === d.territory.uf ? "#075c70" : "#c4d7e8"}
                  />
                ))}
              </svg>
              <figcaption>
                <strong>
                  {d.territory.uf} · {d.total} processos no recorte
                </strong>
                <p>
                  O destaque indica a UF do município fictício. Os valores
                  abrangem apenas o município autorizado.
                </p>
                <small>
                  Fonte cartográfica · IBGE, malha simplificada das UFs
                </small>
              </figcaption>
            </figure>
          )}
          <p>
            Município autorizado · {d.territory.name} (
            {d.territory.uf ?? "UF não informada"}) ·{" "}
            {d.territory.region ?? "Região não informada"}
          </p>
          <section
            className="table-wrap"
            aria-label="Custos municipais"
            ref={observeOverflow}
          >
            <table>
              <caption>Custos estimados no território simulado</caption>
              <thead>
                <tr>
                  {[
                    "Processos",
                    "Pacientes",
                    "Total",
                    "Por processo",
                    "Por paciente",
                  ].map((label) => (
                    <th key={label} scope="col">
                      {label}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>{d.total}</td>
                  <td>{d.pacientes}</td>
                  <td>{money(d.custo)}</td>
                  <td>{money(d.ticket)}</td>
                  <td>{money(d.custo / d.pacientes)}</td>
                </tr>
              </tbody>
            </table>
          </section>
          <p>
            O custo por paciente considera as pessoas distintas no recorte, sem
            usar a população municipal.
          </p>
        </article>
      )}
      {page === "Pacientes" && (
        <article>
          <h2>Condições clínicas mais frequentes</h2>
          {d.clinical === null ? (
            <p>
              O ranking exige o recorte municipal completo e dados preenchidos.
              Limpe os filtros para consultar a base municipal.
            </p>
          ) : Object.keys(d.clinical).length ? (
            <>
              <p>
                Pacientes distintos por condição simulada. Grupos pequenos e
                categorias complementares são ocultados por privacidade.
              </p>
              <ol className="clinical">
                {Object.entries(d.clinical).map(([label, n]) => (
                  <li key={label}>
                    <span>{label}</span>
                    <strong>{n} pacientes</strong>
                    <span aria-hidden="true">
                      <i style={{ width: `${(100 * n) / d.pacientes}%` }} />
                    </span>
                  </li>
                ))}
              </ol>
            </>
          ) : (
            <p>Sem grupos publicáveis</p>
          )}
        </article>
      )}
      {page === "Pacientes" && (
        <article>
          <h2>Perfil socioassistencial</h2>
          {d.profileRestricted ? (
            <p>
              Para proteger o perfil dos pacientes, os indicadores sociais só
              aparecem na visão municipal completa. Limpe os filtros para
              consultar.
            </p>
          ) : (
            <>
              <section
                className="table-wrap"
                aria-label="Indicadores sociais"
                ref={observeOverflow}
              >
                <table>
                  <caption>
                    Indicadores sobre {d.pacientes} pacientes distintos
                  </caption>
                  <thead>
                    <tr>
                      <th scope="col">Indicador</th>
                      <th scope="col">Pessoas</th>
                      <th scope="col">Percentual</th>
                    </tr>
                  </thead>
                  <tbody>
                    {(
                      Object.keys(
                        profileLabels,
                      ) as (keyof typeof profileLabels)[]
                    ).map((key) => {
                      const n = d.social[key];
                      return (
                        <tr key={key}>
                          <th scope="row">{profileLabels[key]}</th>
                          {n === null ? (
                            <td colSpan={2}>Indisponível</td>
                          ) : (
                            <>
                              <td>{n}</td>
                              <td>
                                {(n / d.pacientes).toLocaleString("pt-BR", {
                                  style: "percent",
                                  maximumFractionDigits: 1,
                                })}
                              </td>
                            </>
                          )}
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </section>
              <p>
                Os grupos podem se sobrepor. Indicadores ficam indisponíveis
                quando faltam dados ou há menos de cinco pessoas no grupo ou
                fora dele.
              </p>
            </>
          )}
        </article>
      )}
      {page === "Custos" && (
        <article>
          <h2>Custo típico e dispersão</h2>
          <p>
            A metade central dos custos estimados fica entre o primeiro e o
            terceiro quartil.
          </p>
          {Object.keys(d.quartiles).length ? (
            <section
              className="table-wrap"
              aria-label="Quartis"
              ref={observeOverflow}
            >
              <table>
                <caption>Estimativas por tipo de demanda</caption>
                <thead>
                  <tr>
                    {[
                      "Demanda",
                      "Processos",
                      "Pacientes",
                      "1º quartil",
                      "Mediana",
                      "3º quartil",
                    ].map((x) => (
                      <th scope="col" key={x}>
                        {x}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(d.quartiles).map(([label, x]) => (
                    <tr key={label}>
                      <th scope="row">{label}</th>
                      <td>{x.cases}</td>
                      <td>{x.people}</td>
                      <td>{money(x.values[0])}</td>
                      <td>{money(x.values[1])}</td>
                      <td>{money(x.values[2])}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </section>
          ) : (
            <p>Sem grupos publicáveis</p>
          )}
        </article>
      )}
      {page === "Pacientes" && (
        <article>
          <h2>Custo acumulado por paciente</h2>
          <p>
            Idade média de{" "}
            {d.idade_media.toLocaleString("pt-BR", {
              maximumFractionDigits: 1,
            })}{" "}
            anos. Cada paciente é contado uma vez, mesmo com vários processos.
          </p>
          {Object.keys(d.patientCosts).length ? (
            <section
              className="table-wrap"
              aria-label="Custos por pessoa"
              ref={observeOverflow}
            >
              <table>
                <caption>Faixas de custo no recorte</caption>
                <thead>
                  <tr>
                    <th scope="col">Faixa</th>
                    <th scope="col">Pacientes</th>
                    <th scope="col">Custo estimado</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(d.patientCosts).map(([label, x]) => (
                    <tr key={label}>
                      <th scope="row">{label}</th>
                      <td>{x.people}</td>
                      <td>{money(x.cost)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </section>
          ) : (
            <p>Sem grupos publicáveis</p>
          )}
        </article>
      )}
      {page === "Visão Geral" && (
        <div className="charts">
          <Plot title="Tipos de demanda" series={d.demands} />
          <Plot title="Itens mais demandados" series={d.items} />
        </div>
      )}
    </>
  );
}
