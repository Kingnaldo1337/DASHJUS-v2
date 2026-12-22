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
  order: "number" | "recent" = "recent",
) {
  const [result, set] = useState<{
    query: string;
    page: number;
    order: string;
    data?: Result<M>;
    error?: string;
  }>();
  useEffect(() => {
    if (!enabled) return;
    let active = true;
    const timer = window.setTimeout(
      () => {
        api("cases/search", { query, page, order, ids_only: mode === "ids" })
          .then((data) => {
            if (active) set({ query, page, order, data });
          })
          .catch((error) => {
            if (active) set({ query, page, order, error: error.message });
          });
      },
      query ? 250 : 0,
    );
    return () => {
      active = false;
      window.clearTimeout(timer);
    };
  }, [mode, enabled, query, page, order]);
  if (
    enabled &&
    result?.query === query &&
    result.page === page &&
    result.order === order
  )
    return result;
  return undefined;
}
