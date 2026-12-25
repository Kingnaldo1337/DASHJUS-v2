import { useEffect, useRef, useState } from "react";
import { CircleHelp, Volume2 } from "lucide-react";
import type { Claim } from "./client";
import { GLOSSARY } from "./content";
const advice: Record<string, string> = {
  "Visão Geral":
    "Escolha o período de ajuizamento e aplique os filtros. Abaixo dos gráficos, use Ver valores para consultar os números.",
  Processos:
    "Pesquise por número, item, fase, etapa ou desfecho, com ou sem acentos. Ordene por número ou pela última movimentação. Expanda o histórico para conferir as movimentações.",
  Andamento:
    "Compare a Justiça e a Saúde. A liminar não confirma que o pedido foi atendido.",
  Demandas:
    "Compare as quantidades por tipo de demanda e confira os itens no recorte.",
  Medicamentos:
    "Examine os componentes da assistência farmacêutica e os grupos protegidos.",
  Competência:
    "Consulte a simulação e confira o ano de referência. A decisão sobre competência exige revisão jurídica.",
  Custos:
    "Compare os valores mensais e por demanda. Os custos são estimados e não comprovam gastos executados.",
  Geografia:
    "O acesso ao município é definido pelo perfil. Cada grupo publicável precisa ter ao menos cinco pacientes.",
  Pacientes:
    "Cada pessoa conta uma vez no recorte. A faixa de idade aparece pela década inicial.",
  "Gestão interna":
    "Revise a atividade recente. No modo protegido você também pode administrar contas do seu município e importar a amostra.",
  "Meu acompanhamento":
    "Escolha o processo e consulte a decisão, o atendimento e o próximo passo. O prazo não é uma consulta agendada.",
  "Meus processos":
    "Use a busca, confira o histórico e baixe um resumo em PDF.",
};
export function answer(question: string, manager: boolean) {
  const tokens = question
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .split(/[^a-z0-9]+/);
  const match = (keys: string) =>
    keys.split(" ").some((k) => tokens.includes(k));
  if (match("senha login entrar acesso codigo"))
    return "No modo protegido, use o usuário, a senha e o código do autenticador. Para recuperar acesso, solicite um convite ao administrador. Não compartilhe códigos.";
  if (match("prazo prazos atraso vencido data datas"))
    return "O prazo começa com a intimação. Os dias são corridos. Prazo vencido indica cumprimento pendente depois da data limite.";
  if (match("liminar decisao sentenca procedencia procedente"))
    return "A liminar é provisória. Procedente significa que o pedido foi acolhido. A decisão não comprova a entrega do tratamento.";
  if (match("erro problema relato sugestao"))
    return "Abra a página de ajuda, selecione uma categoria e envie o relato. A resposta fica nessa página. Não inclua dados pessoais.";
  if (match("pdf resumo documento baixar"))
    return advice[manager ? "Processos" : "Meus processos"];
  if (match("acompanhar andamento processo processos situacao"))
    return advice[manager ? "Andamento" : "Meu acompanhamento"];
  if (manager && match("filtro filtros custos periodo indicadores"))
    return advice["Visão Geral"];
  if (match("advogado contato contatos defensoria telefone"))
    return "Procure a Defensoria ou o representante que acompanha seu processo. Esta demonstração não contém contatos institucionais verificados.";
  for (const [k, v] of Object.entries(GLOSSARY))
    if (match(k.toLowerCase().split(" / ").join(" "))) return v;
  return "Posso explicar prazos, decisões, acesso, documentos e navegação. Não consulto processos individuais.";
}
export function Guide({
  page,
  pages,
  manager,
  navigate,
}: {
  page: string;
  pages: string[];
  manager: boolean;
  navigate: (i: number) => void;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [i, set] = useState(0);
  const [reply, respond] = useState("");
  return (
    <>
      <button
        aria-label="Ver tutorial e assistente"
        title="Ver tutorial e assistente"
        onClick={() => {
          set(pages.indexOf(page));
          respond("");
          dialog.current?.showModal();
        }}
      >
        <CircleHelp />
      </button>
      <dialog ref={dialog} aria-labelledby="guide-title">
        <button className="sub" onClick={() => dialog.current?.close()}>
          Fechar
        </button>
        <h2 id="guide-title">Tutorial do portal</h2>
        <div aria-live="polite">
          <strong>
            {i + 1} de {pages.length} · {pages[i]}
          </strong>
          <p>
            {advice[pages[i]] ??
              "Consulte o glossário, relate problemas ou avalie a experiência."}
          </p>
        </div>
        <div className="guide-buttons">
          <button disabled={!i} onClick={() => set(i - 1)}>
            Anterior
          </button>
          <button disabled={i + 1 === pages.length} onClick={() => set(i + 1)}>
            Próxima
          </button>
          <button
            onClick={() => {
              navigate(i);
              dialog.current?.close();
            }}
          >
            Abrir página
          </button>
        </div>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            respond(
              answer(
                String(new FormData(e.currentTarget).get("topic")),
                manager,
              ),
            );
            e.currentTarget.reset();
          }}
        >
          <label>
            Assistente local · pergunte sobre o portal
            <input
              name="topic"
              placeholder="O que é uma liminar?"
              maxLength={120}
              required
              autoComplete="off"
            />
          </label>
          <button>Perguntar</button>
        </form>
        <output>{reply}</output>
        <small>
          As perguntas ficam somente neste navegador. Não digite dados pessoais.
        </small>
      </dialog>
    </>
  );
}
export function Speak({ row }: { row: Claim }) {
  const [status, set] = useState("");
  useEffect(() => () => window.speechSynthesis?.cancel(), []);
  function read() {
    const engine = window.speechSynthesis;
    const voice = engine
      ?.getVoices()
      .find((x) => x.localService && x.lang.toLowerCase().startsWith("pt"));
    if (!voice) {
      set(
        "Voz local em português indisponível. Use o leitor de tela do dispositivo.",
      );
      return;
    }
    engine.cancel();
    const text = new SpeechSynthesisUtterance(
      "Justiça. " + row.court + ". Saúde. " + row.health + ". " + row.next,
    );
    text.voice = voice;
    text.lang = voice.lang;
    text.onend = () => set("");
    text.onerror = () => set("Não foi possível ler o resumo.");
    set("Lendo resumo");
    engine.speak(text);
  }
  return (
    <div>
      <button className="sub" onClick={read}>
        <Volume2 />
        Ouvir resumo
      </button>
      {status === "Lendo resumo" && (
        <button
          onClick={() => {
            window.speechSynthesis.cancel();
            set("");
          }}
        >
          Parar
        </button>
      )}
      <output>{status}</output>
    </div>
  );
}
