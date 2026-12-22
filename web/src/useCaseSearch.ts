import { useEffect, useState } from "react";
import { api, type Claim } from "./client";

type Mode = "cases" | "ids";
type Result<M extends Mode> = {
  items: (M extends "ids" ? Pick<Claim, "id"> : Claim)[];
  total: number;
};

export function useCaseSearch<M extends Mode>(
  mode: M,
  enabled: boolean,
  query: string,
  page = 1,
) {
  const [result, set] = useState<{
    query: string;
    page: number;
    data?: Result<M>;
    error?: string;
  }>();
  useEffect(() => {
    if (!enabled) return;
    let active = true;
    const timer = window.setTimeout(
      () => {
        api("cases/search", { query, page, ids_only: mode === "ids" })
          .then((data) => {
            if (active) set({ query, page, data });
          })
          .catch((error) => {
            if (active) set({ query, page, error: error.message });
          });
      },
      query ? 250 : 0,
    );
    return () => {
      active = false;
      window.clearTimeout(timer);
    };
  }, [mode, enabled, query, page]);
  if (enabled && result?.query === query && result.page === page) return result;
  return undefined;
}
