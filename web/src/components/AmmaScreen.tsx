"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { Portrait } from "@/components/art/People";
import { Thinking } from "@/components/art/Thread";
import { LanguagePicker, Medicines, MemoryCard, Tabs, VoiceButton, WhyPanel } from "@/components/pieces";
import { Alert, Bell, Fall, Lock } from "@/components/ui/Icon";
import { Banner } from "@/components/ui/Shell";
import { VisitSheet } from "@/components/VisitSheet";
import { playReply, playVoiceNote } from "@/lib/audio";
import { nameOf, t } from "@/lib/i18n";
import { useApi, usePerson, useSession, type Api } from "@/lib/session";
import type { Language, Memory, TurnResult } from "@/lib/types";

type Tab = "talk" | "medicines" | "memories" | "privacy" | "sheet";
interface Exchange extends TurnResult {
  key: number;
  said: string;
}
export type AmmaEvent = "asked_family" | "found" | "unknown" | "fall";
type Run = (said: string, path: string, json?: unknown) => Promise<void>;

const STARTERS: Record<Language, string[]> = {
  "hi-IN": ["क्या मैंने दवा ले ली?", "दूसरी चाबी किसके पास है?", "प्रिया कब आएगी?"],
  "kn-IN": ["ನಾನು ಮಾತ್ರೆ ತೆಗೆದುಕೊಂಡೆನಾ?", "ಮನೆಯ ಇನ್ನೊಂದು ಕೀಲಿ ಯಾರ ಹತ್ತಿರ ಇದೆ?", "ಪ್ರಿಯಾ ಯಾವಾಗ ಬರುತ್ತಾಳೆ?"],
  "en-IN": ["Did I take my tablet?", "Who has the spare key?", "When is Priya coming?"],
};

/** `prompt` lets the guided tour ask for her; every request still goes through the same path. */
export function AmmaScreen({ prompt, onEvent }: { prompt?: { id: number; text: string }; onEvent?: (e: AmmaEvent) => void }) {
  const [language, setLanguage] = useState<Language>("hi-IN");
  const { epoch } = useSession();
  const { api, state, messages, offline, refresh, dismiss } = usePerson("parent", language);
  const [tab, setTab] = useState<Tab>("talk");
  const [talk, setTalk] = useState<Exchange[]>([]);
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);
  const counter = useRef(0);
  const end = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setTalk([]);
    setTab("talk");
  }, [epoch]);
  useEffect(() => {
    if (talk.length) end.current?.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }, [talk]);

  const run: Run = useCallback(
    async (said, path, json) => {
      setBusy(true);
      setProblem(null);
      try {
        const out = await api<TurnResult>(path, { method: "POST", json });
        setTalk((old) => [...old.slice(-7), { ...out, said, key: ++counter.current }]);
        const voice = out.memory?.voice_note_id;
        void playReply(out.reply).then(() => (voice ? playVoiceNote(api, voice) : undefined));
        if (out.reply?.key === "asked") onEvent?.("asked_family");
        if (out.reply?.key === "unknown") onEvent?.("unknown");
        if (out.reply?.key === "fall_ask") onEvent?.("fall");
        if (out.memory && out.why) onEvent?.("found");
        await refresh();
      } catch (err) {
        setProblem(err instanceof Error ? err.message : "Something went wrong.");
      } finally {
        setBusy(false);
      }
    },
    [api, onEvent, refresh],
  );
  const say = useCallback((words: string) => run(words, "/say", { text: words }), [run]);

  const ready = state !== null;
  const lastPrompt = useRef(0);
  useEffect(() => {
    if (!prompt || !ready || prompt.id === lastPrompt.current) return;
    lastPrompt.current = prompt.id;
    setTab("talk");
    void say(prompt.text);
  }, [prompt, say, ready]);

  if (!state) return <p className="p-6 text-ink-soft">{offline ?? "…"}</p>;
  const asking = state.emergency?.status === "asking";
  const latest = talk.at(-1);

  return (
    <div className="flex flex-col gap-4" lang={language}>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-4">
          <Portrait who="parent" size={58} ring />
          <h2 className="display m-0 text-[1.9rem]">{nameOf(state.parent, language)}</h2>
        </div>
        <LanguagePicker value={language} onChange={setLanguage} />
      </div>

      {(offline ?? problem) && <Banner tone="alert">{offline ?? problem}</Banner>}

      {asking && (
        <section className="panel arrive border-alert/40 bg-alert-wash p-5" role="alert">
          <p className="m-0 flex items-center gap-2 text-[1.25rem] font-semibold text-alert">
            <Fall size={24} /> {latest?.reply?.key === "fall_ask" ? latest.reply.text : t("areYouOkay", language)}
          </p>
          <div className="mt-4 flex flex-wrap gap-3">
            <button type="button" className="btn btn-ok btn-lg" onClick={() => void run(t("imOkay", language), "/emergency/okay")}>
              {t("imOkay", language)}
            </button>
            <button type="button" className="btn btn-alert btn-lg" onClick={() => void say(t("cantGetUp", language))}>
              {t("cantGetUp", language)}
            </button>
          </div>
        </section>
      )}

      {messages.map((m) => {
        const sender = nameOf(
          state.members.find((p) => m.title.startsWith(p.name)),
          language,
        );
        return (
          <section key={m.id} className="panel arrive p-5" aria-live="polite">
            <p className="m-0 flex items-center gap-2 text-[0.95rem] font-semibold text-ink-soft">
              <Bell size={16} /> {m.kind === "memory_answer" ? t("answered", language, sender) : m.title}
            </p>
            <p className="m-0 mt-2 text-[1.25rem] leading-snug">{m.body}</p>
            <div className="mt-4 flex flex-wrap gap-3">
              {m.data.voice_note_id && <VoiceButton api={api} id={m.data.voice_note_id} label={t("listen", language, sender)} />}
              <button type="button" className="btn btn-ghost" onClick={() => void dismiss(m.id)}>
                {t("okay", language)}
              </button>
            </div>
          </section>
        );
      })}

      <Tabs<Tab>
        value={tab}
        onChange={setTab}
        tabs={[
          { id: "talk", label: t("talk", language) },
          { id: "medicines", label: t("medicines", language) },
          { id: "memories", label: t("memories", language) },
          { id: "privacy", label: t("privacy", language) },
          { id: "sheet", label: t("doctor", language) },
        ]}
      />

      {tab === "talk" && (
        <>
          {(state.pinned?.length ?? 0) > 0 && (
            <section className="flex flex-col gap-2">
              <p className="m-0 text-[0.88rem] font-semibold text-ink-soft">{t("pinned", language)}</p>
              {state.pinned!.map((m) => (
                <MemoryCard key={m.id} memory={m} reader={language} api={api} />
              ))}
            </section>
          )}
          <div className="flex min-h-[90px] flex-col gap-4" aria-live="polite">
            {talk.map((x) => (
              <div key={x.key} className="arrive flex flex-col gap-3">
                {x.said && <p className="bubble bubble-user m-0 text-[1.15rem]">{x.said}</p>}
                {x.reply && (
                  <p className="m-0 text-[1.25rem] leading-snug" lang={x.reply.language}>
                    {x.reply.text}
                  </p>
                )}
                {x.memory && <MemoryCard memory={x.memory} reader={language} api={api} big />}
                {x.key === latest?.key && !asking && (
                  <Choices exchange={x} language={language} run={run} openMemories={() => setTab("memories")} refresh={refresh} />
                )}
                {x.why && <WhyPanel why={x.why} language={language} />}
              </div>
            ))}
            {busy && <Thinking>{t("thinking", language)}</Thinking>}
            <div ref={end} />
          </div>
          <div className="flex flex-wrap gap-2">
            {STARTERS[language].map((s) => (
              <button key={s} type="button" className="chip chip-say cursor-pointer" disabled={busy} onClick={() => void say(s)}>
                {s}
              </button>
            ))}
          </div>
          <form
            className="flex gap-2"
            onSubmit={(e) => {
              e.preventDefault();
              if (!text.trim()) return;
              void say(text.trim());
              setText("");
            }}
          >
            <input
              className="field field-lg flex-1"
              value={text}
              maxLength={500}
              onChange={(e) => setText(e.target.value)}
              placeholder={t("placeholder", language)}
              aria-label={t("placeholder", language)}
            />
            <button type="submit" className="btn btn-primary" disabled={busy || !text.trim()}>
              {t("send", language)}
            </button>
          </form>
          <button
            type="button"
            className="btn btn-ghost self-start"
            disabled={busy || asking}
            onClick={() => void run("", "/emergency/fall")}
          >
            <Fall size={18} /> {t("fallButton", language)}
          </button>
        </>
      )}

      {tab === "medicines" && (
        <Medicines
          rows={state.medicines ?? []}
          language={language}
          onTaken={async (id) => {
            await api(`/medicines/${id}/taken`, { method: "POST" }).catch((e: Error) => setProblem(e.message));
            await refresh();
          }}
        />
      )}
      {tab === "memories" && <Memories api={api} language={language} />}
      {tab === "privacy" && <Rules api={api} language={language} />}
      {tab === "sheet" && <VisitSheet api={api} language={language} />}
    </div>
  );
}

/** What she can tap next. Anything that records or shares something waits here for her. */
function Choices({
  exchange: x,
  language,
  run,
  openMemories,
  refresh,
}: {
  exchange: Exchange;
  language: Language;
  run: Run;
  openMemories: () => void;
  refresh: () => Promise<void>;
}) {
  const api = useApi("parent", language);
  const [done, setDone] = useState(false);
  const offer = done ? undefined : x.offer;
  const act = (said: string, path: string, json?: unknown) => {
    setDone(true);
    void run(said, path, json);
  };
  const refuse = (
    <button type="button" className="btn btn-ghost btn-lg" onClick={() => setDone(true)}>
      {t("no", language)}
    </button>
  );
  return (
    <>
      {x.medicines && (
        <Medicines
          rows={x.medicines}
          language={language}
          onTaken={offer?.kind === "confirm_medicine" ? async (id) => act(t("took", language), `/medicines/${id}/taken`) : undefined}
        />
      )}
      {x.options && !done && (
        <div className="flex flex-col gap-2">
          {x.options.map((m) => (
            <button
              key={m.id}
              type="button"
              className="list-row text-[1.1rem]"
              onClick={() => act(t("yes", language), `/questions/${x.question_id}/choose`, { memory_id: m.id })}
            >
              {m.in_languages?.[language] ?? m.text}
            </button>
          ))}
        </div>
      )}
      <div className="flex flex-wrap gap-3">
        {offer?.kind === "ask_family" && (
          <>
            <button
              type="button"
              className="btn btn-primary btn-lg"
              onClick={() => act(t("askFamily", language), `/questions/${offer.question_id}/ask`, { member_id: offer.member_id })}
            >
              {x.options ? t("noneAsk", language) : t("askFamily", language)}
            </button>
            {refuse}
          </>
        )}
        {offer?.kind === "send_message" && (
          <>
            <button
              type="button"
              className="btn btn-primary btn-lg"
              onClick={() => act(t("yes", language), "/messages/send", { member_id: offer.member_id, text: offer.text })}
            >
              {t("yes", language)}
            </button>
            {refuse}
          </>
        )}
        {offer?.kind === "ask_or_remember" && (
          <>
            <button type="button" className="btn btn-primary" onClick={() => act(offer.text, "/ask", { text: offer.text })}>
              {t("iAsk", language)}
            </button>
            <button type="button" className="btn btn-ghost" onClick={() => act(offer.text, "/remember", { text: offer.text })}>
              {t("rememberIt", language)}
            </button>
          </>
        )}
        {offer?.kind === "open_memories" && (
          <button type="button" className="btn btn-primary" onClick={openMemories}>
            {t("memories", language)}
          </button>
        )}
        {(offer?.kind === "call_for_help" || (x.maybe_help && !done)) && (
          <button type="button" className="btn btn-alert btn-lg" onClick={() => act(t("callHelp", language), "/emergency/help")}>
            <Alert size={20} /> {t("callHelp", language)}
          </button>
        )}
      </div>
      {offer?.kind === "pin" && (
        <div className="rounded-[12px] border border-line bg-card p-4">
          <p className="m-0 text-[1.1rem]">{offer.reply.text}</p>
          <div className="mt-3 flex gap-3">
            <button
              type="button"
              className="btn btn-primary"
              onClick={() => {
                setDone(true);
                void api("/pin", { json: { memory_id: offer.memory_id } }).then(refresh);
              }}
            >
              {t("pinIt", language)}
            </button>
            <button type="button" className="btn btn-ghost" onClick={() => setDone(true)}>
              {t("no", language)}
            </button>
          </div>
        </div>
      )}
    </>
  );
}

function Memories({ api, language }: { api: Api; language: Language }) {
  const [rows, setRows] = useState<Memory[] | null>(null);
  const load = useCallback(() => api<Memory[]>("/memories").then(setRows, () => setRows([])), [api]);
  useEffect(() => void load(), [load]);
  if (!rows) return <p className="text-ink-soft">…</p>;
  return (
    <div className="flex flex-col gap-3">
      {rows.map((m) => (
        <MemoryCard key={m.id} memory={m} reader={language} api={api}>
          <div className="mt-3 flex items-center justify-between gap-3">
            <span className="flex items-center gap-1.5 text-[0.88rem] text-ink-soft">
              {m.visibility === "hers" && <Lock size={14} />}
              {t(m.visibility === "hers" ? "onlyMe" : "shared", language)}
            </span>
            <button type="button" className="btn btn-ghost" onClick={() => void api(`/memories/${m.id}`, { method: "DELETE" }).then(load)}>
              {t("forget", language)}
            </button>
          </div>
        </MemoryCard>
      ))}
    </div>
  );
}

interface RulesOut {
  hers: { id: string; topic: string }[];
  log: { id: string; principal_id: string; decision: string; summary: string }[];
}

function Rules({ api, language }: { api: Api; language: Language }) {
  const [out, setOut] = useState<RulesOut | null>(null);
  const [code, setCode] = useState("");
  useEffect(() => void api<RulesOut>("/rules").then(setOut, () => setOut({ hers: [], log: [] })), [api]);
  if (!out) return <p className="text-ink-soft">…</p>;
  const health = out.hers.find((r) => r.topic === "health");
  const toggle = () =>
    health ? api<RulesOut>(`/rules/${health.id}`, { method: "DELETE" }) : api<RulesOut>("/rules", { json: { topic: "health" } });
  return (
    <div className="flex flex-col gap-4">
      <label className="panel flex cursor-pointer items-start gap-3 p-4 text-[1.1rem]">
        <input
          type="checkbox"
          className="mt-1.5 h-5 w-5 accent-[var(--alert)]"
          checked={Boolean(health)}
          onChange={() => void toggle().then(setOut)}
        />
        <span>
          {t("noHealth", language)}
          <span className="mt-1 block text-[0.92rem] text-ink-soft">{t("exceptEmergency", language)}</span>
        </span>
      </label>
      <div className="panel flex flex-wrap items-center gap-x-5 gap-y-3 p-4">
        {code ? (
          <>
            <output className="tnum text-[2rem] font-bold tracking-[0.18em]">{code}</output>
            <span className="text-[0.98rem] text-ink-soft">{t("watchCode", language)}</span>
          </>
        ) : (
          <button
            type="button"
            className="btn btn-ghost"
            onClick={() => void api<{ code: string }>("/watch/code", { json: {} }).then((r) => setCode(r.code), () => undefined)}
          >
            {t("connectWatch", language)}
          </button>
        )}
      </div>
      <details className="panel p-4 text-[0.95rem]" lang="en">
        <summary className="cursor-pointer font-semibold">What was shared or refused ({out.log.length})</summary>
        <ul className="m-0 mt-3 flex list-none flex-col gap-2 p-0 text-ink-soft">
          {out.log.map((row) => (
            <li key={row.id}>
              <strong className={row.decision === "allow" ? "text-ok" : "text-alert"}>
                {row.decision === "allow" ? "Shared" : "Refused"}
              </strong>{" "}
              · {row.principal_id} · {row.summary}
            </li>
          ))}
        </ul>
      </details>
    </div>
  );
}
