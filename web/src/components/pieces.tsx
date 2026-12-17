"use client";

import { useState, type ReactNode } from "react";
import { Portrait, Wave, type Person } from "@/components/art/People";
import { Check, Clock, Speaker } from "@/components/ui/Icon";
import { playVoiceNote } from "@/lib/audio";
import { LANGUAGES, LANGUAGE_NAMES, t } from "@/lib/i18n";
import type { Api } from "@/lib/session";
import type { Language, Medicine, Memory, Why } from "@/lib/types";
import { cn } from "@/lib/utils";

export function LanguagePicker({ value, onChange }: { value: Language; onChange: (l: Language) => void }) {
  return (
    <div className="no-print flex rounded-full border border-line bg-card p-1" role="group" aria-label="Language">
      {LANGUAGES.map((l) => (
        <button
          key={l.id}
          type="button"
          lang={l.id}
          aria-pressed={value === l.id}
          onClick={() => onChange(l.id)}
          className={cn(
            "cursor-pointer rounded-full border-0 px-3 py-1.5 text-[0.88rem] font-semibold",
            value === l.id ? "bg-ink text-paper" : "bg-transparent text-ink-soft",
          )}
        >
          {l.label}
        </button>
      ))}
    </div>
  );
}

/** Somebody's own words. A checked sentence is shown in the reader's language, with the original under it. */
export function Words({
  note,
  reader,
  big,
}: {
  note: Pick<Memory, "text" | "language" | "in_languages">;
  reader: Language;
  big?: boolean;
}) {
  const mine = note.in_languages?.[reader];
  const translated = mine !== undefined && mine !== note.text;
  return (
    <>
      <p lang={mine ? reader : note.language} className={cn("m-0 leading-snug text-ink", big ? "text-[1.45rem]" : "text-[1.05rem]")}>
        {mine ?? note.text}
      </p>
      {translated && (
        <p lang={note.language} className="m-0 mt-1 text-[0.88rem] text-ink-faint">
          {LANGUAGE_NAMES[note.language]}: {note.text}
        </p>
      )}
      {!note.in_languages && note.language !== reader && (
        <p className="m-0 mt-1 text-[0.82rem] text-ink-faint">
          {LANGUAGE_NAMES[note.language]} · {t("notTranslated", reader)}
        </p>
      )}
    </>
  );
}

const FACES: Record<Person, true> = { parent: true, rahul: true, priya: true, lakshmi: true };

/** Plays somebody's recording. The wave moves only while they are speaking. */
export function VoiceButton({ api, id, label, className }: { api: Api; id: string; label: string; className?: string }) {
  const [on, setOn] = useState(false);
  return (
    <button
      type="button"
      className={cn("btn btn-primary voice-btn", className)}
      onClick={() => {
        setOn(true);
        void playVoiceNote(api, id)
          .catch(() => undefined)
          .finally(() => setOn(false));
      }}
    >
      <Speaker size={18} />
      {label}
      <Wave bars={9} playing={on} />
    </button>
  );
}

export function MemoryCard({
  memory,
  reader,
  api,
  big,
  children,
}: {
  memory: Memory;
  reader: Language;
  api: Api;
  big?: boolean;
  children?: ReactNode;
}) {
  const who = memory.said_by_names[reader];
  return (
    <div className="panel-sunk p-4">
      <p className="m-0 mb-2.5 flex items-center gap-2.5 text-[0.92rem] font-semibold">
        {memory.said_by in FACES && <Portrait who={memory.said_by as Person} size={34} />}
        {who} <span className="font-normal text-ink-soft">{memory.date}</span>
      </p>
      <Words note={memory} reader={reader} big={big} />
      {memory.voice_note_id && <VoiceButton api={api} id={memory.voice_note_id} label={t("listen", reader, who)} className="mt-3" />}
      {children}
    </div>
  );
}

const PERCENT = (n: number) => `${Math.round(Math.max(0, Math.min(1, n)) * 100)}%`;

/** The decision, laid open: how close the match was, where the cut-off sits, and what came second. */
export function WhyPanel({ why, language }: { why: Why; language: Language }) {
  const strong = why.score !== null && why.score >= why.answer_cutoff;
  const verdict = {
    found: strong
      ? "Strong enough to show."
      : `Not strong on its own, but ${why.lead?.toFixed(2)} ahead of anything else, so it was shown.`,
    unsure: "Too close to call, so Suraksha asked instead of guessing.",
    unknown: "Nothing was close enough, so Suraksha said it doesn't know.",
  }[why.status];
  return (
    <details className="rounded-[12px] border border-line bg-card px-4 py-3 text-[0.9rem]">
      <summary className="cursor-pointer font-semibold text-ink-soft">{t("why", language)}</summary>
      <div className="mt-3 flex flex-col gap-2.5 text-ink-soft" lang="en">
        {why.score !== null && (
          <div>
            <div className="relative h-3 rounded-full bg-paper-sunk" aria-hidden>
              <div className={cn("h-3 rounded-full", why.status === "found" ? "bg-ok" : "bg-warn")} style={{ width: PERCENT(why.score) }} />
              <span className="absolute -top-1 h-5 w-0.5 bg-ink-faint" style={{ left: PERCENT(why.maybe_cutoff) }} />
              <span className="absolute -top-1 h-5 w-0.5 bg-ink" style={{ left: PERCENT(why.answer_cutoff) }} />
            </div>
            <p className="m-0 mt-2">
              Match score <strong className="tnum text-ink">{why.score.toFixed(2)}</strong>. {verdict}
            </p>
            <p className="m-0 mt-1">
              Below <span className="tnum">{why.maybe_cutoff.toFixed(2)}</span> it says “I don&apos;t know”. From{" "}
              <span className="tnum">{why.answer_cutoff.toFixed(2)}</span> it answers. In between, the note must be at least{" "}
              <span className="tnum">{why.lead_cutoff.toFixed(2)}</span> ahead of the next one.
            </p>
          </div>
        )}
        <p className="m-0">Param 2 Embedding compared the meaning of the question with {why.compared_with} notes.</p>
        {why.runner_up && why.status !== "unknown" && (
          <p className="m-0">
            Next closest ({why.runner_up.score.toFixed(2)}): {why.runner_up.text}
          </p>
        )}
        {why.replaced && <p className="m-0">A newer note replaced this one: {why.replaced}</p>}
        {!why.calibrated && <p className="m-0">Cut-offs are placeholders until the evaluation has been run.</p>}
      </div>
    </details>
  );
}

export function Medicines({ rows, language, onTaken }: { rows: Medicine[]; language: Language; onTaken?: (id: string) => Promise<void> }) {
  const [saving, setSaving] = useState<string | null>(null);
  return (
    <ul className="m-0 flex list-none flex-col gap-2.5 p-0">
      {rows.map((m) => (
        <li key={m.id} className="flex items-center justify-between gap-3 rounded-[12px] border border-line bg-card px-4 py-3">
          <span className="text-[1.15rem] text-ink">
            {m.names[language]} <span className="tnum ml-1 text-[0.9rem] text-ink-faint">{m.time}</span>
          </span>
          {m.taken ? (
            <span className="flex items-center gap-1.5 font-semibold text-ok">
              <Check size={18} /> {t("took", language)} <span className="tnum">{m.taken_at}</span>
            </span>
          ) : onTaken ? (
            <button
              type="button"
              className="btn btn-primary"
              disabled={saving === m.id}
              onClick={() => {
                setSaving(m.id);
                void onTaken(m.id).finally(() => setSaving(null));
              }}
            >
              <Check size={18} /> {t("took", language)}
            </button>
          ) : (
            <span className="flex items-center gap-1.5 text-ink-soft">
              <Clock size={16} /> {t("left", language)}
            </span>
          )}
        </li>
      ))}
    </ul>
  );
}

export function Tabs<T extends string>({
  tabs,
  value,
  onChange,
}: {
  tabs: { id: T; label: string }[];
  value: T;
  onChange: (id: T) => void;
}) {
  return (
    <div className="no-print flex gap-1 overflow-x-auto border-b border-line" role="tablist">
      {tabs.map((tab) => (
        <button
          key={tab.id}
          type="button"
          role="tab"
          aria-selected={value === tab.id}
          onClick={() => onChange(tab.id)}
          className={cn(
            "shrink-0 cursor-pointer border-0 border-b-2 bg-transparent px-3.5 py-3 text-[0.95rem] font-semibold",
            value === tab.id ? "border-alert text-ink" : "border-transparent text-ink-soft",
          )}
        >
          {tab.label}
        </button>
      ))}
    </div>
  );
}
