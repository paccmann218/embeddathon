"use client";

import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import type { Language, PersonId, State } from "./types";

const API = (process.env.NEXT_PUBLIC_API_URL ?? "/api").replace(/\/$/, "");
const KEY = "suraksha-yaad-visitor";

export class ApiError extends Error {
  constructor(
    public status: number,
    public code: string,
    message: string,
  ) {
    super(message);
  }
}

async function call<T>(path: string, headers: Record<string, string>, init: { method?: string; json?: unknown } = {}): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API}${path}`, {
      method: init.method ?? (init.json === undefined ? "GET" : "POST"),
      headers: init.json === undefined ? headers : { ...headers, "content-type": "application/json" },
      body: init.json === undefined ? undefined : JSON.stringify(init.json),
    });
  } catch {
    throw new ApiError(0, "network", "Can't reach Suraksha. Check your connection.");
  }
  if (res.headers.get("content-type")?.startsWith("audio/")) return (await res.blob()) as T;
  const body = await res.json().catch(() => ({}));
  if (!res.ok) {
    const message = typeof body.message === "string" ? body.message : "Something went wrong. Please try again.";
    throw new ApiError(res.status, body.error ?? "error", message);
  }
  return body as T;
}

export const publicApi = <T,>(path: string) => call<T>(path, {});

interface Session {
  visitor: string | null;
  error: string | null;
  /** Counts up whenever the copy is reset, so screens drop what they were showing. */
  epoch: number;
  reset: () => Promise<void>;
  restart: () => void;
}

const SessionContext = createContext<Session | null>(null);

/** One private copy of the sample family per browser, or the one named in a shared ?v= link. */
export function SessionProvider({ children }: { children: ReactNode }) {
  const [visitor, setVisitor] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [epoch, setEpoch] = useState(0);
  const starting = useRef(false);

  const restart = useCallback(() => {
    if (starting.current) return;
    starting.current = true;
    setError(null);
    call<{ visitor: string }>("/demo/start", {}, { method: "POST" })
      .then((out) => {
        localStorage.setItem(KEY, out.visitor);
        setVisitor(out.visitor);
        setEpoch((n) => n + 1);
      })
      .catch((err: Error) => setError(err.message))
      .finally(() => (starting.current = false));
  }, []);

  useEffect(() => {
    const url = new URL(window.location.href);
    const shared = url.searchParams.get("v");
    if (shared) {
      localStorage.setItem(KEY, shared);
      url.searchParams.delete("v"); // keep the private link out of history and screenshots
      window.history.replaceState(null, "", url);
    }
    const saved = shared ?? localStorage.getItem(KEY);
    if (!saved) return restart();
    call("/state", { "x-visitor": saved })
      .then(() => setVisitor(saved))
      .catch((err: ApiError) => (err.status === 404 ? restart() : setError(err.message)));
  }, [restart]);

  const reset = useCallback(async () => {
    if (!visitor) return;
    await call("/demo/reset", { "x-visitor": visitor }, { method: "POST" });
    setEpoch((n) => n + 1);
  }, [visitor]);

  const value = useMemo(() => ({ visitor, error, epoch, reset, restart }), [visitor, error, epoch, reset, restart]);
  return <SessionContext.Provider value={value}>{children}</SessionContext.Provider>;
}

export function useSession(): Session {
  const session = useContext(SessionContext);
  if (!session) throw new Error("useSession needs SessionProvider");
  return session;
}

/** The API as one person, in one language. */
export function useApi(as: PersonId, language: Language) {
  const { visitor } = useSession();
  return useCallback(
    <T,>(path: string, init?: { method?: string; json?: unknown }) =>
      call<T>(path, { "x-visitor": visitor ?? "", "x-as": as, "x-language": language }, init),
    [visitor, as, language],
  );
}

export type Api = ReturnType<typeof useApi>;

/** One person's screen, refreshed every few seconds. Messages arrive once, so they are kept here. */
export function usePerson(as: PersonId, language: Language) {
  const { visitor, restart } = useSession();
  const api = useApi(as, language);
  const [state, setState] = useState<State | null>(null);
  const [messages, setMessages] = useState<State["messages"]>([]);
  const [offline, setOffline] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    if (!visitor) return;
    try {
      const next = await api<State>("/state");
      setState(next);
      setOffline(null);
      if (next.messages.length) {
        setMessages((old) => [...old, ...next.messages.filter((m) => !old.some((o) => o.id === m.id))]);
      }
    } catch (err) {
      if (err instanceof ApiError && err.status === 404) restart();
      else setOffline(err instanceof Error ? err.message : "Can't reach Suraksha.");
    }
  }, [api, restart, visitor]);

  useEffect(() => {
    void refresh();
    const timer = window.setInterval(() => {
      if (document.visibilityState === "visible") void refresh();
    }, 2500);
    return () => window.clearInterval(timer);
  }, [refresh]);

  const dismiss = useCallback(
    async (id: string) => {
      setMessages((old) => old.filter((m) => m.id !== id));
      await api(`/messages/${id}/done`, { method: "POST" }).catch(() => undefined);
    },
    [api],
  );

  return { api, state, messages, offline, refresh, dismiss };
}
