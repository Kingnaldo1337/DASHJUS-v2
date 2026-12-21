import { useState, useEffect, useRef } from "react";
import { api, money } from "./client";
import { Files, Users, Wallet, Clock, Scale } from "lucide-react";
type Series = Record<string, number>;
type Stats = {
  total: number;
  pacientes: number;
  custo: number;
  tempo: number;
  procedencia_parcial: number | null;
  procedencia: number | null;
  ticket: number;
  julgados: number;
  pendentes: number;
  acordos: number;
  urgentes: number;
  liminar: number;
  protected?: boolean;
  months: Series;
  items: Series;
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
export function Analytics({ page }: { page: string }) {
  const [query, set] = useState(
    page === "Medicamentos" ? "demand=Medicamento" : "",
  );
  const [data, update] = useState<Stats>();
  const [error, fail] = useState("");
  useEffect(() => {
    let active = true;
    update(undefined);
    fail("");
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
            if (v) q.set(k, String(v));
          });
          set(q.toString());
        }}
        onReset={() => set(page === "Medicamentos" ? "demand=Medicamento" : "")}
      >
        <label>
          Início
          <input type="date" name="start" />
        </label>
        <label>
          Fim
          <input type="date" name="end" />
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
      </form>
      {error ? (
        <p role="alert">{error}</p>
      ) : !data ? (
        <p>Carregando…</p>
      ) : data.protected ? (
        <article>
          Recorte protegido. São necessários pelo menos cinco pacientes
          distintos.
        </article>
      ) : (
        <Results d={data} page={page} />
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
  const cards = [
    ["Total de Processos", d.total, Files],
    ["Pacientes Ativos", d.pacientes, Users],
    ["Custo Total", compact(d.custo), Wallet],
    ["Tempo Médio", Math.round(d.tempo) + " dias", Clock],
    [
      "Taxa de Procedência",
      d.procedencia == null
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
              {d.procedencia_parcial == null
                ? "Não se aplica"
                : d.procedencia_parcial.toLocaleString("pt-BR", {
                    maximumFractionDigits: 1,
                  }) + "%"}
            </strong>
          </div>
          <div>
            Pendentes de julgamento<strong>{d.pendentes}</strong>
          </div>
          <div>
            Acordos<strong>{d.acordos}</strong>
          </div>
        </div>
        <p>
          Dos {d.julgados} julgados de mérito, apenas os procedentes entram no
          numerador. Há {d.pendentes} pendentes e {d.acordos} acordos fora do
          cálculo. Uma decisão favorável não confirma a entrega.
        </p>
        <p>
          Ticket médio de {money(d.ticket)} · {d.urgentes} urgentes ·{" "}
          {Number(d.liminar).toFixed(1)}% com liminar
        </p>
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
        {page === "Demandas" ? (
          <Plot title="Itens demandados" series={d.items} />
        ) : ["Medicamentos", "Competência"].includes(page) ? (
          <Plot
            title="Componente da assistência farmacêutica"
            series={d.components}
          />
        ) : (
          <Plot title="Desfecho processual" series={d.results} />
        )}
      </div>
    </>
  );
}
