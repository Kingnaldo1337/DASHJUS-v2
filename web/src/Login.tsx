import { useState } from "react";
import { api } from "./client";
function createSecret() {
  const chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";
  return Array.from(
    crypto.getRandomValues(new Uint8Array(32)),
    (n) => chars[n % 32],
  ).join("");
}
export function Login({ load }: { load: () => void }) {
  const [secret, set] = useState("");
  const [error, fail] = useState("");
  return (
    <>
      <h1>
        {secret ? "Ativar ou recuperar acesso" : "Entrar com verificação"}
      </h1>
      <form
        className="credentials"
        onSubmit={(e) => {
          e.preventDefault();
          const body = Object.fromEntries(new FormData(e.currentTarget));
          api(secret ? "enroll" : "login", secret ? { ...body, secret } : body)
            .then(load)
            .catch((e) => fail(e.message));
        }}
      >
        <label>
          Usuário
          <input autoComplete="username" name="handle" required />
        </label>
        {secret && (
          <>
            <label>
              Convite local
              <input name="invitation" required type="password" />
            </label>
            <div>
              Adicione esta chave ao aplicativo autenticador (TOTP de 30
              segundos).
              <br />
              <code>{secret}</code>
            </div>
          </>
        )}
        <label>
          {secret ? "Nova senha (12 caracteres ou mais)" : "Senha"}
          <input
            type="password"
            autoComplete={secret ? "new-password" : "current-password"}
            name="password"
            minLength={12}
            required
          />
        </label>
        <label>
          Código do autenticador
          <input
            inputMode="numeric"
            autoComplete="one-time-code"
            name="code"
            pattern="[0-9]{6}"
            required
          />
        </label>
        <button>Entrar</button>
        {error && <span role="alert">{error}</span>}
      </form>
      <button
        onClick={() => {
          set(secret ? "" : createSecret());
          fail("");
        }}
      >
        {secret ? "Voltar" : "Ativar ou recuperar com convite"}
      </button>
    </>
  );
}
