"use client";

import { useEffect, useRef, useState } from "react";
import { Portrait } from "@/components/art/People";
import { LanguagePicker, Medicines, MemoryCard, Tabs, WhyPanel, Words } from "@/components/pieces";
import { Alert, Bell, Mic, Phone } from "@/components/ui/Icon";
import { Banner } from "@/components/ui/Shell";
import { VisitSheet } from "@/components/VisitSheet";
import { startRecording, type Recording } from "@/lib/audio";
import { enablePush } from "@/lib/push";
import { usePerson, useSession, type Api } from "@/lib/session";
import type { Card, Language, Memory, Question, TurnResult } from "@/lib/types";

type Tab = "now" | "ask" | "card" | "sheet";

export function FamilyScreen({
  as,
  draft,
  onAnswered,
}: {
  as: "rahul" | "priya";
  draft?: { id: number; text: string };
  onAnswered?: () => void;
}) {
  const [language, setLanguage] = useState<Language>("en-IN");
  const { epoch } = useSession();
  const { api, state, messages, offline, refresh, dismiss } = usePerson(as, language);
  const [tab, setTab] = useState<Tab>("now");
  const [pushNote, setPushNote] = useState<string | null>(null);
  useEffect(() => setTab("now"), [epoch]);

  if (!state) return <p className="p-6 text-ink-soft">{offline ?? "…"}</p>;
  const me = state.members.find((m) => m.id === as);
  const urgent = state.emergency?.status === "family_told";
  const notes = messages.filter((m) => m.kind !== "memory_question" && m.kind !== "emergency");
  const waiting = state.questions?.length ?? 0;

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-4">
          <Portrait who={as} size={58} ring />
          <h2 className="display m-0 text-[1.9rem]">{me?.name}</h2>
        </div>
        <LanguagePicker value={language} onChange={setLanguage} />
      </div>
      {offline && <Banner tone="alert">{offline}</Banner>}
      {urgent && (
        <section className="panel arrive border-alert/40 bg-alert-wash p-5" role="alert">
          <p className="m-0 flex items-center gap-2 text-[1.2rem] font-semibold text-alert">
            <Alert size={22} /> {state.parent.name} may need help now
          </p>
          <p className="m-0 mt-1 text-ink-soft">What Suraksha knows: {state.emergency?.reason}.</p>
          <div className="mt-4 flex flex-wrap gap-3">
            <button type="button" className="btn btn-alert" onClick={() => setTab("card")}>
              Open the emergency card
            </button>
            <button
              type="button"
              className="btn btn-ghost"
              onClick={() => void api("/emergency/close", { method: "POST" }).then(refresh, refresh)}
            >
              She is safe now
            </button>
          </div>
        </section>
      )}
      <Tabs<Tab>
        value={tab}
        onChange={setTab}
        tabs={[
          { id: "now", label: waiting ? `Today (${waiting})` : "Today" },
          { id: "ask", label: "Ask" },
          { id: "card", label: "Emergency card" },
          { id: "sheet", label: "Doctor visit" },
        ]}
      />
      {tab === "now" && (
        <>
          {state.questions?.map((q) => (
            <AnswerBox
              key={q.id}
              question={q}
              parent={state.parent.name}
              api={api}
              draft={draft}
              onDone={() => {
                onAnswered?.();
                void refresh();
              }}
            />
          ))}
          {notes.map((m) => (
            <section key={m.id} className="panel p-4">
              <p className="m-0 flex items-center gap-2 text-[0.9rem] font-semibold text-ink-soft">
                <Bell size={16} /> {m.title}
              </p>
              <p className="m-0 mt-1.5 text-[1.1rem]">{m.body}</p>
              <button type="button" className="btn btn-ghost mt-3" onClick={() => void dismiss(m.id)}>
                Okay
              </button>
            </section>
          ))}
          {!waiting && !notes.length && (
            <div className="quiet-day">
              <Portrait who="parent" size={76} />
              <p className="m-0 max-w-[34ch]">
                Nothing needs you right now. When {state.parent.name} asks something nobody has told Suraksha, it can appear here.
              </p>
            </div>
          )}
          <div>
            <button
              type="button"
              className="btn btn-ghost"
              onClick={() => void enablePush(api).then(setPushNote, (e: Error) => setPushNote(e.message))}
            >
              <Bell size={18} /> Notify me on this device
            </button>
            {pushNote && <p className="m-0 mt-2 text-[0.9rem] text-ink-soft">{pushNote}</p>}
          </div>
        </>
      )}
      {tab === "ask" && <Ask api={api} language={language} parent={state.parent.name} />}
      {tab === "card" && <EmergencyCard api={api} language={language} urgent={urgent} />}
      {tab === "sheet" && <VisitSheet api={api} language={language} />}
    </div>
  );
}

function AnswerBox({
  question,
  parent,
  api,
  draft,
  onDone,
}: {
  question: Question;
  parent: string;
  api: Api;
  draft?: { id: number; text: string };
  onDone: () => void;
}) {
  const [text, setText] = useState("");
  const [clip, setClip] = useState<Recording | null>(null);
  const [recording, setRecording] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const active = useRef<Awaited<ReturnType<typeof startRecording>> | null>(null);

  useEffect(() => {
    if (draft) setText(draft.text);
  }, [draft]);

  const toggle = async () => {
    setProblem(null);
    try {
      if (active.current) {
        const finished = active.current;
        active.current = null;
        setRecording(false);
        setClip(await finished.stop());
      } else {
        setClip(null);
        active.current = await startRecording();
        setRecording(true);
      }
    } catch {
      setRecording(false);
      setProblem("The microphone isn't available. You can still answer by typing.");
    }
  };

  const send = async () => {
    setBusy(true);
    setProblem(null);
    try {
      await api(`/questions/${question.id}/answer`, {
        json: { text: text.trim(), audio_base64: clip?.audio_base64 ?? null, mime_type: clip?.mime_type ?? null },
      });
      onDone();
    } catch (err) {
      setProblem(err instanceof Error ? err.message : "Something went wrong.");
      setBusy(false);
    }
  };

  return (
    <section className="panel arrive border-warn/45 bg-warn-wash p-5">
      <p className="m-0 flex items-center gap-3 font-semibold text-ink-soft">
        <Portrait who="parent" size={40} />
        {parent} asked, and nobody has told Suraksha yet:
      </p>
      <p className="m-0 mt-2 text-[1.35rem] leading-snug" lang={question.language}>
        {question.text}
      </p>
      <label className="mt-4 block text-[0.9rem] font-semibold" htmlFor={`a-${question.id}`}>
        Answer once, in any language
      </label>
      <textarea
        id={`a-${question.id}`}
        className="field mt-1.5"
        rows={2}
        maxLength={500}
        value={text}
        onChange={(e) => setText(e.target.value)}
      />
      <div className="mt-3 flex flex-wrap items-center gap-3">
        <button type="button" className={recording ? "btn btn-alert" : "btn btn-ghost"} onClick={() => void toggle()}>
          <Mic size={18} /> {recording ? "Stop recording" : clip ? "Record again" : "Add your voice"}
        </button>
        {clip && <audio controls src={clip.url} className="h-10 max-w-[220px]" />}
        <button
          type="button"
          className="btn btn-primary"
          disabled={busy || recording || text.trim().length < 2}
          onClick={() => void send()}
        >
          Send to {parent}
        </button>
      </div>
      <p className="m-0 mt-2 text-[0.88rem] text-ink-soft">
        {parent} reads Hindi. If you type in English, record your voice in Hindi so she can follow. Suraksha finds the answer by what you
        type and plays your voice back exactly as you recorded it.
      </p>
      {problem && <p className="m-0 mt-2 text-alert">{problem}</p>}
    </section>
  );
}

function Ask({ api, language, parent }: { api: Api; language: Language; parent: string }) {
  const [text, setText] = useState("");
  const [out, setOut] = useState<TurnResult | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  return (
    <div className="flex flex-col gap-4">
      <p className="m-0 text-ink-soft">Search notes that were written to be shared. What {parent} keeps for herself never appears here.</p>
      <form
        className="flex gap-2"
        onSubmit={(e) => {
          e.preventDefault();
          if (!text.trim()) return;
          setProblem(null);
          void api<TurnResult>("/ask", { json: { text: text.trim() } }).then(setOut, (err: Error) => setProblem(err.message));
        }}
      >
        <input
          className="field flex-1"
          value={text}
          maxLength={500}
          onChange={(e) => setText(e.target.value)}
          placeholder="Did she eat lunch?"
          aria-label="Your question"
        />
        <button type="submit" className="btn btn-primary" disabled={!text.trim()}>
          Ask
        </button>
      </form>
      {problem && <Banner tone="alert">{problem}</Banner>}
      {out?.reply && <p className="m-0 text-[1.1rem]">{out.reply.text}</p>}
      {out?.memory && <MemoryCard memory={out.memory} reader={language} api={api} />}
      {out?.options?.map((m) => (
        <MemoryCard key={m.id} memory={m} reader={language} api={api} />
      ))}
      {out?.why && <WhyPanel why={out.why} language={language} />}
    </div>
  );
}

const LINES = { spare_key: "Spare key", allergies: "Allergies", doctor: "Doctor" } as const;

function EmergencyCard({ api, language, urgent }: { api: Api; language: Language; urgent: boolean }) {
  const [card, setCard] = useState<Card | null>(null);
  const [ideas, setIdeas] = useState<Record<string, Memory[]> | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  useEffect(() => {
    api<Card>("/emergency/card").then(setCard, (e: Error) => setProblem(e.message));
  }, [api, urgent]);
  if (!card) return problem ? <Banner tone="alert">{problem}</Banner> : <p className="text-ink-soft">…</p>;
  const set = (field: string, memory_id: string | null) =>
    void api<Card>("/emergency/confirm", { json: { field, memory_id } }).then(setCard, (e: Error) => setProblem(e.message));
  return (
    <div className="flex flex-col gap-4">
      {problem && <Banner tone="alert">{problem}</Banner>}
      <a className="btn btn-alert btn-lg btn-block" href={`tel:${card.number}`}>
        <Phone size={20} /> Call {card.number}
      </a>
      <p className="m-0 rounded-[12px] bg-paper-deep px-4 py-3">
        <strong>Address: </strong>
        {card.address ?? "shown only in an emergency"}
      </p>
      {card.lines.map((line) => (
        <section key={line.field} className="panel p-4">
          <div className="flex items-center justify-between gap-3">
            <h4 className="m-0 text-[1rem]">{LINES[line.field]}</h4>
            {line.status === "confirmed" && !urgent && (
              <button type="button" className="btn btn-ghost" onClick={() => set(line.field, null)}>
                Change
              </button>
            )}
          </div>
          {line.status === "confirmed" && line.memory && (
            <div className="mt-2">
              <Words note={line.memory} reader={language} big />
              <p className="m-0 mt-1 text-[0.88rem] text-ink-soft">
                Confirmed by family. First said by {line.memory.said_by_names["en-IN"]}.
              </p>
            </div>
          )}
          {line.status === "not_recorded" && <p className="m-0 mt-2 font-semibold">Not recorded yet</p>}
          {line.status === "private" && <p className="m-0 mt-2 text-ink-soft">Kept private</p>}
          {line.status === "not_recorded" &&
            ideas?.[line.field]?.map((m) => (
              <button key={m.id} type="button" className="list-row mt-2" onClick={() => set(line.field, m.id)}>
                <span className="flex-1">{m.in_languages?.[language] ?? m.text}</span>
                <span className="font-semibold text-ok">Use this</span>
              </button>
            ))}
          {line.status === "not_recorded" && ideas && !ideas[line.field]?.length && (
            <p className="m-0 mt-2 text-[0.92rem] text-ink-soft">No note about this was found. Ask her, or add one.</p>
          )}
        </section>
      ))}
      {!urgent && card.lines.some((l) => l.status === "not_recorded") && (
        <button
          type="button"
          className="btn btn-primary self-start"
          onClick={() => void api<Record<string, Memory[]>>("/emergency/suggestions").then(setIdeas, (e: Error) => setProblem(e.message))}
        >
          Find these in her notes
        </button>
      )}
      {card.medicines && (
        <section>
          <h4 className="m-0 mb-2 text-[1rem]">Today&apos;s medicines</h4>
          <Medicines rows={card.medicines} language={language} />
        </section>
      )}
      <p className="m-0 text-[0.9rem] text-ink-soft">
        Suraksha suggests and a person confirms. A missing fact says so and is never guessed. Automatic calls and WhatsApp are in practice
        mode.
      </p>
    </div>
  );
}
