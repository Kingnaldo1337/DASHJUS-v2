import { useState } from "react";
import { api, RateLimitError } from "./client";
export type Account = {
  id: number;
  handle: string;
  role: string;
  active: boolean;
  own: boolean;
  municipal_admin: boolean;
  import_grant: boolean;
};
export function Accounts({
  accounts,
  reload,
}: {
  accounts: Account[];
  reload: () => void;
}) {
  const [role, choose] = useState("paciente");
  const [message, set] = useState("");
  function change(path: string, body: object) {
    api(path, body)
      .then(() => {
        set("Alteração registrada.");
        reload();
      })
      .catch((error) =>
        set(
          error instanceof RateLimitError
            ? error.message
            : "Operação recusada. Confira o identificador, o vínculo e as permissões.",
        ),
      );
  }
  return (
    <section>
      <h2>Contas do município</h2>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          const f = new FormData(e.currentTarget);
          change("accounts", {
            handle: f.get("handle"),
            role,
            patient: role === "paciente" ? Number(f.get("patient")) : null,
          });
        }}
      >
        <label>
          Usuário local
          <input name="handle" required pattern="[a-z][a-z0-9]{3,31}" />
        </label>
        <label>
          Perfil
          <select value={role} onChange={(e) => choose(e.target.value)}>
            <option value="paciente">Paciente</option>
            <option value="gestor">Gestor</option>
          </select>
        </label>
        {role === "paciente" && (
          <label>
            Paciente sintético
            <input type="number" min="1" max="60" name="patient" required />
          </label>
        )}
        <button>Cadastrar</button>
      </form>
      <p>
        Após o cadastro, o administrador local deve emitir um convite de
        ativação. Novos gestores começam sem permissão para importar ou
        administrar contas. Suspender uma conta remove a autorização de
        importação.
      </p>
      <output>{message}</output>
      {accounts.map((a) => (
        <p key={a.id} className="account-row">
          <b id={`account-${a.id}`}>{a.handle}</b> · {a.role} ·{" "}
          {a.active ? "Ativa" : "Suspensa"}{" "}
          {a.municipal_admin && " · Administração municipal"}
          {a.active && a.role === "gestor" && !a.municipal_admin && (
            <button
              className="sub"
              aria-describedby={`account-${a.id}`}
              onClick={() => {
                const action = a.import_grant
                  ? "Revogar importação"
                  : "Autorizar importação";
                if (window.confirm(action + " para " + a.handle + "?"))
                  change("accounts/" + a.id + "/import", {
                    allowed: !a.import_grant,
                  });
              }}
            >
              {a.import_grant ? "Revogar importação" : "Autorizar importação"}
            </button>
          )}{" "}
          {!a.own && !a.municipal_admin && (
            <button
              className="sub"
              aria-describedby={`account-${a.id}`}
              onClick={() => {
                if (
                  window.confirm(
                    (a.active ? "Suspender " : "Reativar ") + a.handle + "?",
                  )
                )
                  change("accounts/" + a.id, { active: !a.active });
              }}
            >
              {a.active ? "Suspender" : "Reativar"}
            </button>
          )}
        </p>
      ))}
    </section>
  );
}
