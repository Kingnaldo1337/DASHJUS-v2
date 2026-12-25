import { useCaseSearch } from "./useCaseSearch";
import { ReviewPlan, type Plan } from "./ReviewPlan";
import { Guide, Speak } from "./Guide";
import { Import } from "./Import";
import { Support } from "./Support";
import { Accounts, type Account } from "./Accounts";
import { Login } from "./Login";
import { useState, useEffect, useRef } from "react";
import { createRoot } from "react-dom/client";
import {
  Scale,
  Activity,
  LayoutDashboard,
  Files,
  Clock,
  Pill,
  Wallet,
  Users,
  ShieldCheck,
  MessageCircle,
  LogOut,
  MapPin,
  HeartPulse,
  Contrast,
  Type,
  ChevronRight,
  Menu,
  X,
} from "lucide-react";
import { api, type Profile, type Claim } from "./client";
import { Analytics } from "./Analytics";
import "./style.css";
const manager = [
  "Visão Geral",
  "Processos",
  "Andamento",
  "Demandas",
  "Medicamentos",
  "Competência",
  "Custos",
  "Geografia",
  "Pacientes",
  "Gestão interna",
  "Ajuda e feedback",
];
const patient = ["Meu acompanhamento", "Meus processos", "Ajuda e contato"];
const icons = [
  LayoutDashboard,
  Files,
  Clock,
  Activity,
  Pill,
  Scale,
  Wallet,
  MapPin,
  Users,
  ShieldCheck,
  MessageCircle,
];
function Brand() {
  return (
    <div className="brand">
      <Scale size={38} />
      <div>
        DASHJUS<small>Judicialização na Saúde</small>
      </div>
    </div>
  );
}
function History({ id }: { id: number }) {
  const [events, set] =
    useState<{ at: string; track: string; description: string }[]>();
  const [error, fail] = useState("");
  return (
    <details
      onToggle={(e) => {
        if (e.currentTarget.open && !events)
          api("history/" + id)
            .then(set)
            .catch((e) => fail(e.message));
      }}
    >
      <summary>Histórico de movimentações</summary>
      {error || (
        <ol>
          {events?.map((x, i) => (
            <li key={i}>
              {x.at.split("-").reverse().join("/")} · {x.track} ·{" "}
              {x.description}
            </li>
          ))}
        </ol>
      )}
    </details>
  );
}
function Follow({ claims }: { claims: Claim[] }) {
  const [id, choose] = useState(claims[0]?.id);
  const row = claims.find((x) => x.id === id);
  if (!row)
    return (
      <article>Nenhum processo vinculado. Consulte Ajuda e contato.</article>
    );
  return (
    <>
      <article>
        <label>
          1. Escolha o processo que quer consultar
          <select value={id} onChange={(e) => choose(Number(e.target.value))}>
            {claims.map((x) => (
              <option value={x.id} key={x.id}>
                {x.item} · #{x.id}
              </option>
            ))}
          </select>
        </label>
        <p>Iniciado em {row.filed.split("-").reverse().join("/")}</p>
      </article>
      <h2>2. Veja como está agora</h2>
      <div className="charts follow">
        <article>
          <Scale /> Justiça<strong>{row.court}</strong>
          <p>{row.judicial_stage}</p>
          <p>Próximo passo na Justiça · {row.judicial_next}</p>
          <p>Uma decisão favorável não confirma o atendimento.</p>
        </article>
        <article>
          <HeartPulse /> Saúde<strong>{row.health}</strong>
          {row.health_stage !== row.health && <p>{row.health_stage}</p>}
          <p>Próxima etapa prevista na Saúde · {row.health_forecast}</p>
          <small>A previsão não confirma o atendimento.</small>
          <p>Referência da simulação · 31/12/2025</p>
        </article>
      </div>
      <article className={row.late ? "late" : "next"}>
        <h2>3. O que você precisa fazer agora</h2>
        <strong>{row.next}</strong>
        <p>
          Decisão favorável ·{" "}
          {row.decision?.split("-").reverse().join("/") ?? "Sem registro"}
          <br />
          Intimação ·{" "}
          {row.notice?.split("-").reverse().join("/") ?? "Sem registro"}
        </p>
        <p>
          Prazo simulado ·{" "}
          {row.deadline?.split("-").reverse().join("/") ??
            "Ainda não informado"}{" "}
          {row.late ? "· Prazo vencido" : ""}
        </p>
        <small>
          Exemplo fictício para avaliação do portal. Não use para tomar decisões
          reais.
        </small>
      </article>
      <article>
        <History key={id} id={id} />
        <p>
          <a href={"/api/pdf/" + id}>Baixar resumo em PDF</a>
        </p>
      </article>
    </>
  );
}
function normalizeTerm(value: string) {
  return value.normalize("NFKD").replace(/\p{M}/gu, "").trim().toLowerCase();
}
function Cases({
  claims,
  track,
  locked,
}: {
  claims?: Claim[];
  track: boolean;
  locked: boolean;
}) {
  const [search, set] = useState("");
  const [page, go] = useState(1);
  const [order, sort] = useState<"number" | "recent">(
    track ? "recent" : "number",
  );
  const result = useCaseSearch("cases", !claims, search, page, order);
  const term = normalizeTerm(search);
  const filtered =
    claims?.filter((x) =>
      normalizeTerm(
        [
          "#" + x.id,
          x.item,
          x.phase,
          x.judicial_stage,
          x.health_stage,
          x.outcome,
        ].join(" "),
      ).includes(term),
    ) ??
    result?.data?.items ??
    [];
  const total = claims ? filtered.length : result?.data?.total;
  const pages = Math.ceil((total ?? 0) / 10);
  return (
    <>
      {track && (
        <>
          {!search && <Analytics page="Andamento" monthly={locked} />}
          <h2>Consultar um processo</h2>
          <p>
            A consulta individual pesquisa os processos autorizados do
            município. Limpe a busca para voltar aos indicadores.
          </p>
        </>
      )}
      <label>
        Buscar por número, item ou desfecho
        <input
          type="search"
          aria-describedby="search-help"
          value={search}
          maxLength={100}
          onChange={(e) => {
            set(e.target.value);
            go(1);
          }}
        />
      </label>
      <p id="search-help">
        Também é possível buscar por fase ou etapa da Justiça ou da Saúde
        {!claims && ", município ou UF"}. Acentos são opcionais.
      </p>
      {!claims && (
        <label>
          Ordenar por
          <select
            value={order}
            onChange={(e) => {
              sort(e.target.value === "number" ? "number" : "recent");
              go(1);
            }}
          >
            <option value="number">Número crescente</option>
            <option value="recent">Movimentação mais recente</option>
          </select>
        </label>
      )}
      {result?.error ? (
        <p role="alert">{result.error}</p>
      ) : (
        <output>
          {total === undefined
            ? "Buscando processos…"
            : total === 1
              ? "1 processo"
              : total + " processos"}
        </output>
      )}
      {!claims && (pages > 1 || page > 1) && (
        <div className="case-pages">
          <button
            className="sub"
            disabled={page === 1}
            onClick={() => go(page - 1)}
          >
            Anterior
          </button>
          <span aria-live="polite">
            {pages ? `Página ${page} de ${pages}` : "…"}
          </span>
          <button
            className="sub"
            disabled={page >= pages}
            onClick={() => go(page + 1)}
          >
            Próxima
          </button>
        </div>
      )}
      {filtered.map((x) => (
        <article key={x.id}>
          <h2>
            Processo #{x.id} · {x.item}
          </h2>
          <p>
            Ajuizado em {x.filed.split("-").reverse().join("/")}
            {x.urgent ? " · Urgente" : ""}
          </p>
          <div className="charts">
            <p>
              <Scale /> Justiça · {x.outcome}
            </p>
            <p>
              <HeartPulse /> Saúde · {x.health}
            </p>
          </div>
          <p>
            Fase · {x.phase} · Última movimentação em{" "}
            {x.last.split("-").reverse().join("/")}
          </p>
          <p>
            Etapa judicial · {x.judicial_stage}. Etapa da saúde ·{" "}
            {x.health_stage}.
          </p>
          {track && (
            <>
              <p>
                Liminar · {x.injunction ? "Sim" : "Não"} · Intimação ·{" "}
                {x.notice?.split("-").reverse().join("/") ?? "Sem registro"} ·
                Prazo simulado ·{" "}
                {x.deadline?.split("-").reverse().join("/") ?? "Sem registro"}
              </p>
              <p>
                Próxima etapa prevista ·{" "}
                {x.started ? x.health_forecast : x.next_stage}
              </p>
              <p>{x.next}</p>
            </>
          )}
          <History id={x.id} />
          <Speak row={x} />
          <a href={"/api/pdf/" + x.id}>Baixar resumo em PDF</a>
        </article>
      ))}
    </>
  );
}
function Help() {
  const [message, set] = useState("");
  return (
    <article>
      <h2>Como acompanhar seu processo</h2>
      <p>
        Busque o número na lista de processos. A situação na Justiça indica o
        desfecho judicial. A situação na Saúde informa o acompanhamento do
        atendimento.
      </p>
      <p>
        Esta demonstração não recebe solicitações reais. Procure sua secretaria
        de saúde para orientações.
      </p>
      <h2>Avalie sua experiência</h2>
      {[1, 2, 3, 4, 5].map((r) => (
        <button
          key={r}
          onClick={() =>
            api("feedback", { rating: r })
              .then(() => set("Avaliação registrada."))
              .catch((e) => set(e.message))
          }
        >
          {r}
        </button>
      ))}
      <output>{message}</output>
    </article>
  );
}
function Admin() {
  const [data, set] = useState<{
    editable: boolean;
    canImport: boolean;
    reviewPlan: Plan | null;
    municipality: { name: string; uf: string | null; region: string | null };
    accounts: Account[];
    events: { event: string; at: string; role: string }[];
    rating: number | null;
  }>();
  const [error, fail] = useState("");
  function reload() {
    api("admin")
      .then(set)
      .catch((e) => fail(e.message));
  }
  useEffect(reload, []);
  return (
    <article>
      {data && (
        <>
          <h2>Município autorizado</h2>
          <p>
            {[
              data.municipality.name,
              data.municipality.uf,
              data.municipality.region,
            ]
              .filter(Boolean)
              .join(" · ")}
          </p>
          <p>
            {data.editable ? "Administração municipal" : "Consulta municipal"} ·{" "}
            {data.canImport
              ? "Importação habilitada"
              : "Sem permissão para importar"}
          </p>
        </>
      )}
      {data?.reviewPlan && (
        <ReviewPlan
          plan={data.reviewPlan}
          editable={data.editable}
          reload={reload}
        />
      )}
      {data?.editable && <Accounts accounts={data.accounts} reload={reload} />}
      {data?.canImport && <Import admin={data.editable} reload={reload} />}
      <h2>
        Avaliação média ·{" "}
        {data?.rating ? Number(data.rating).toFixed(1) : "Sem avaliações"}
      </h2>
      {data && (data.editable || data.events.length > 0) && (
        <h2>Atividade recente</h2>
      )}
      {error}
      {data?.events.map((x, i) => (
        <p key={i}>
          {new Date(x.at).toLocaleString("pt-BR")} · {x.role} · {x.event}
        </p>
      ))}
    </article>
  );
}
function App() {
  const [locked, mode] = useState(true);
  const [user, set] = useState<Profile | null>();
  const [index, select] = useState(0);
  const [expanded, expand] = useState(false);
  const toggle = useRef<HTMLButtonElement>(null);
  const navigation = useRef<HTMLElement>(null);
  useEffect(() => {
    const nav = navigation.current;
    const current = nav?.querySelector<HTMLElement>("[aria-current]");
    if (!expanded && nav && current && nav.scrollWidth > nav.clientWidth) {
      nav.scrollLeft +=
        current.getBoundingClientRect().left - nav.getBoundingClientRect().left;
    }
    if (!expanded) return;
    function close(event: KeyboardEvent) {
      if (
        event.key === "Escape" &&
        (navigation.current?.contains(document.activeElement) ||
          document.activeElement === toggle.current)
      ) {
        expand(false);
        toggle.current?.focus();
      }
    }
    document.addEventListener("keydown", close);
    return () => document.removeEventListener("keydown", close);
  }, [expanded, index]);
  const [error, fail] = useState("");
  useEffect(() => {
    api("mode")
      .then((r) => mode(r.locked))
      .catch(() => fail("Serviço indisponível"));
  }, []);
  function load() {
    api("home")
      .then(set)
      .catch(() => set(null));
  }
  useEffect(load, []);
  useEffect(() => {
    if (!user) return;
    const expire = () => {
      set(null);
      select(0);
      expand(false);
      fail("Sessão encerrada. Entre novamente.");
    };
    let deadline = Date.parse(user.deadline);
    const absolute = Date.parse(user.expires);
    const check = () => {
      if (Date.now() >= deadline) expire();
    };
    let timer = window.setTimeout(expire, Math.max(0, deadline - Date.now()));
    const renew = (event: Event) => {
      const next = Math.min(absolute, (event as CustomEvent<number>).detail);
      if (next > deadline) {
        deadline = next;
        clearTimeout(timer);
        timer = window.setTimeout(expire, Math.max(0, deadline - Date.now()));
      }
    };
    window.addEventListener("session-deadline", renew);
    window.addEventListener("session-ended", expire);
    document.addEventListener("visibilitychange", check);
    return () => {
      clearTimeout(timer);
      window.removeEventListener("session-ended", expire);
      window.removeEventListener("session-deadline", renew);
      document.removeEventListener("visibilitychange", check);
    };
  }, [user]);

  function enter(role: string) {
    api("demo/" + role, {})
      .then(load)
      .catch((e) => fail(e.message));
  }
  if (user === undefined) return <main>Carregando…</main>;
  if (!user)
    return (
      <main className="login">
        <section>
          <Brand />
          {locked ? (
            <Login load={load} />
          ) : (
            <>
              <h1>Selecione seu portal</h1>
              <p>Demonstração local com dados sintéticos</p>
              <button onClick={() => enter("gestor")}>
                <LayoutDashboard />
                Portal do gestor
                <ChevronRight />
              </button>
              <button onClick={() => enter("paciente")}>
                <HeartPulse />
                Portal do paciente
                <ChevronRight />
              </button>
            </>
          )}
          {error}
        </section>
      </main>
    );
  const mgr = user.role === "gestor",
    pages = mgr ? manager : patient,
    page = pages[index];
  return (
    <div className="shell">
      <aside>
        <Brand />
        <small>PORTAL DO {mgr ? "GESTOR" : "PACIENTE"}</small>
        <div className={expanded ? "portal-menu expanded" : "portal-menu"}>
          <button
            className="menu-toggle"
            ref={toggle}
            aria-controls="portal-navigation"
            aria-label="Menu de páginas"
            aria-expanded={expanded}
            onClick={() => expand(!expanded)}
          >
            {expanded ? <X /> : <Menu />}
          </button>
          <nav
            ref={navigation}
            id="portal-navigation"
            aria-label="Páginas do portal"
          >
            {pages.map((label, i) => {
              const Icon = mgr ? icons[i] : [Clock, Files, MessageCircle][i];
              return (
                <button
                  aria-current={i === index ? "page" : undefined}
                  key={label}
                  onClick={() => {
                    select(i);
                    expand(false);
                  }}
                >
                  <Icon />
                  {label}
                </button>
              );
            })}
          </nav>
        </div>
        <button
          onClick={() =>
            api("logout", {})
              .then(() => location.reload())
              .catch((e) => fail(e.message))
          }
        >
          <LogOut />
          Sair
        </button>
      </aside>
      <main>
        <header>
          <span>
            <MapPin />
            {user.city} · Dados sintéticos
          </span>
          <button
            aria-label="Contraste"
            onClick={() => document.body.classList.toggle("contrast")}
          >
            <Contrast />
          </button>
          <button
            aria-label="Ampliar texto"
            onClick={() => document.documentElement.classList.toggle("large")}
          >
            <Type />
          </button>
          <Guide
            page={page}
            pages={pages}
            manager={mgr}
            navigate={(i) => {
              select(i);
              expand(false);
            }}
          />
        </header>
        <h1>{page}</h1>
        {error}
        {page.startsWith("Ajuda") ? (
          <>
            <Help />
            <Support profile={user} />
          </>
        ) : page === "Gestão interna" ? (
          <Admin />
        ) : !mgr && index === 0 ? (
          <Follow claims={user.claims} />
        ) : !mgr || index === 1 || index === 2 ? (
          <Cases
            key={page}
            locked={locked}
            claims={mgr ? undefined : user.claims}
            track={page === "Andamento" || index === 0}
          />
        ) : (
          <Analytics key={page} page={page} monthly={locked} />
        )}
      </main>
    </div>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
