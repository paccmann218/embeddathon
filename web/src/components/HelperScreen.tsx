"use client";

import { useCallback, useEffect, useState } from "react";
import { Portrait } from "@/components/art/People";
import { LanguagePicker, MemoryCard } from "@/components/pieces";
import { Banner } from "@/components/ui/Shell";
import { nameOf, t } from "@/lib/i18n";
import { usePerson, useSession } from "@/lib/session";
import type { CareSentence, Language, Memory } from "@/lib/types";

interface Suggestions {
  suggestions: CareSentence[];
  nothing_fits: boolean;
}

const EXAMPLE = "ಅಮ್ಮ ಮಧ್ಯಾಹ್ನ ಏನೂ ತಿನ್ನಲಿಲ್ಲ";

export function HelperScreen() {
  const [language, setLanguage] = useState<Language>("kn-IN");
  const { epoch } = useSession();
  const { api, state, offline } = usePerson("lakshmi", language);
  const [text, setText] = useState("");
  const [found, setFound] = useState<Suggestions | null>(null);
  const [notes, setNotes] = useState<Memory[]>([]);
  const [status, setStatus] = useState<{ tone: "ok" | "alert"; text: string } | null>(null);
  const [busy, setBusy] = useState(false);

  const ready = state !== null;
  const load = useCallback(
    () =>
      api<Memory[]>("/memories").then(
        (rows) => setNotes(rows.filter((m) => m.said_by === "lakshmi").slice(0, 6)),
        () => undefined,
      ),
    [api],
  );
  useEffect(() => {
    if (ready) void load();
  }, [load, ready, epoch]);

  const run = async (work: () => Promise<void>) => {
    setBusy(true);
    setStatus(null);
    try {
      await work();
    } catch (err) {
      setStatus({ tone: "alert", text: err instanceof Error ? err.message : "Something went wrong." });
    } finally {
      setBusy(false);
    }
  };
  const save = (json: { care_id?: string; text?: string }) =>
    run(async () => {
      await api("/care/notes", { json });
      setFound(null);
      setText("");
      setStatus({ tone: "ok", text: t("saved", language) });
      await load();
    });

  if (!state) return <p className="p-6 text-ink-soft">{offline ?? "…"}</p>;
  return (
    <div className="flex flex-col gap-4" lang={language}>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-4">
          <Portrait who="lakshmi" size={58} ring />
          <h2 className="display m-0 text-[1.9rem]">
            {nameOf(
              state.members.find((m) => m.id === "lakshmi"),
              language,
            )}
          </h2>
        </div>
        <LanguagePicker value={language} onChange={setLanguage} />
      </div>
      {offline && <Banner tone="alert">{offline}</Banner>}
      {status && <Banner tone={status.tone}>{status.text}</Banner>}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          if (text.trim()) void run(async () => setFound(await api<Suggestions>("/care/suggest", { json: { text: text.trim() } })));
        }}
      >
        <label htmlFor="care" className="text-[1.05rem] font-semibold">
          {t("writeNote", language)}
        </label>
        <textarea
          id="care"
          className="field field-lg mt-2"
          rows={2}
          maxLength={500}
          value={text}
          onChange={(e) => setText(e.target.value)}
        />
        <div className="mt-3 flex flex-wrap items-center gap-2">
          <button type="submit" className="btn btn-primary" disabled={busy || !text.trim()}>
            {t("findSentence", language)}
          </button>
          {language === "kn-IN" && (
            <button type="button" className="chip chip-say cursor-pointer" onClick={() => setText(EXAMPLE)}>
              {EXAMPLE}
            </button>
          )}
        </div>
      </form>
      {found && (
        <section className="panel arrive p-4">
          <p className="m-0 text-[1.05rem] font-semibold">{t(found.nothing_fits ? "nothingFits" : "whichOne", language)}</p>
          {!found.nothing_fits && <p className="m-0 mt-1 text-[0.92rem] text-ink-soft">{t("opposites", language)}</p>}
          <div className="mt-3 flex flex-col gap-2">
            {found.suggestions.map((s) => (
              <button key={s.id} type="button" className="list-row" disabled={busy} onClick={() => void save({ care_id: s.id })}>
                <span>
                  <span className="block text-[1.15rem]">{s[language]}</span>
                  <span className="mt-1 block text-[0.88rem] text-ink-soft">
                    {(["hi-IN", "kn-IN", "en-IN"] as const)
                      .filter((l) => l !== language)
                      .map((l) => s[l])
                      .join(" · ")}
                  </span>
                </span>
              </button>
            ))}
            <button type="button" className="btn btn-ghost self-start" disabled={busy} onClick={() => void save({ text: text.trim() })}>
              {t("keepMine", language)}
            </button>
          </div>
        </section>
      )}
      <section className="flex flex-col gap-3">
        <p className="m-0 text-[0.9rem] font-semibold text-ink-soft">{t("recentNotes", language)}</p>
        {notes.map((m) => (
          <MemoryCard key={m.id} memory={m} reader={language} api={api} />
        ))}
      </section>
    </div>
  );
}
