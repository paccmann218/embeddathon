"use client";

import { useCallback, useEffect, useState } from "react";
import { AmmaScreen, type AmmaEvent } from "@/components/AmmaScreen";
import { FamilyScreen } from "@/components/FamilyScreen";
import { HelperScreen } from "@/components/HelperScreen";
import { Portrait } from "@/components/art/People";
import { Crossing, Knots } from "@/components/art/Thread";
import { AppHeader, AppShell, Banner, PillLink } from "@/components/ui/Shell";
import { useSession } from "@/lib/session";
import { cn } from "@/lib/utils";

const FIRST = "गैस की किताब कहाँ रखी है?";
const AGAIN = "गैस वाली कॉपी किधर है?";
const REPLY = "In the second kitchen drawer, under the electricity bills.";

const STEPS: { text: string; button?: string }[] = [
  { text: "Amma asks in Hindi where the gas book is. Nobody has told Suraksha.", button: "Ask for her" },
  { text: "It doesn't guess. On Amma's screen, tap “हाँ, पूछिए” (Yes, ask)." },
  {
    text: "The question reached Rahul. Answer on his phone in English, add your voice in Hindi if you can, then send it.",
    button: "Fill in an answer",
  },
  { text: "Later, Amma asks again in different words.", button: "Ask again" },
  { text: "She gets Rahul's own words. Open “यह जवाब क्यों?” (Why this answer?) to see how it was matched. Then try these:" },
];
const NEXT = [
  "Switch to Lakshmi and send a note in Kannada. Then ask about it in English on Rahul's phone.",
  "Open Rahul's emergency card and confirm the facts. Then practise a fall on Amma's screen.",
  "Type your own question on Amma's screen. Param 2 understands 22 Indian languages and English.",
];

type Other = "rahul" | "priya" | "lakshmi";
const NAMES: Record<Other, string> = { rahul: "Rahul", priya: "Priya", lakshmi: "Lakshmi" };

export default function Demo() {
  const { visitor, error, reset } = useSession();
  const [step, setStep] = useState(0);
  const [other, setOther] = useState<Other>("rahul");
  const [side, setSide] = useState<"amma" | "other">("amma");
  const [prompt, setPrompt] = useState<{ id: number; text: string }>();
  const [draft, setDraft] = useState<{ id: number; text: string }>();
  const [copied, setCopied] = useState(false);
  const [trip, setTrip] = useState<{ id: number; back: boolean } | null>(null);

  // On a phone only one screen fits, so the tour brings the right one forward.
  useEffect(() => setSide(step === 2 ? "other" : "amma"), [step]);

  const onAmma = useCallback((event: AmmaEvent) => {
    setStep((now) => {
      if (now === 0 && event === "unknown") return 1;
      if (now <= 1 && event === "asked_family") return 2;
      // Step 0 too: someone reopening a finished tour already has Rahul's answer saved.
      if ((now === 0 || now === 3) && event === "found") return 4;
      return now;
    });
    if (event === "asked_family") {
      setOther("rahul");
      setTrip({ id: Date.now(), back: false });
    }
  }, []);
  const onAnswered = useCallback(() => {
    setStep((now) => (now === 2 ? 3 : now));
    setTrip({ id: Date.now(), back: true });
  }, []);

  const act = () => {
    if (step === 0) setPrompt({ id: Date.now(), text: FIRST });
    if (step === 2) setDraft({ id: Date.now(), text: REPLY });
    if (step === 3) setPrompt({ id: Date.now(), text: AGAIN });
  };
  const startOver = () =>
    void reset().then(() => {
      setStep(0);
      setPrompt(undefined);
      setDraft(undefined);
      setOther("rahul");
    });
  const copyLink = () => void navigator.clipboard.writeText(`${window.location.origin}/family/?v=${visitor}`).then(() => setCopied(true));

  return (
    <AppShell className="max-w-6xl">
      <div className="no-print">
        <AppHeader
          label="One-minute tour"
          actions={
            <>
              <PillLink onClick={startOver}>Start over</PillLink>
              <PillLink onClick={copyLink}>{copied ? "Link copied" : "Copy link for a second phone"}</PillLink>
              <PillLink href="/how/">How it works</PillLink>
            </>
          }
        />
      </div>
      {error && <Banner tone="alert">{error}</Banner>}
      <section className="panel no-print sticky top-3 z-10 p-4" aria-live="polite">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <p className="m-0 max-w-[66ch] text-[1.05rem] leading-snug">
            <strong className="tnum mr-2 text-alert">
              {step + 1}/{STEPS.length}
            </strong>
            {STEPS[step].text}
          </p>
          {STEPS[step].button && (
            <button type="button" className="btn btn-primary" disabled={!visitor} onClick={act}>
              {STEPS[step].button}
            </button>
          )}
        </div>
        <Knots step={step} total={STEPS.length} />
        {step === STEPS.length - 1 && (
          <ul className="m-0 mt-3 flex list-disc flex-col gap-1 pl-5 text-[0.98rem] text-ink-soft">
            {NEXT.map((n) => (
              <li key={n}>{n}</li>
            ))}
          </ul>
        )}
      </section>
      <div className="no-print flex gap-2 lg:hidden">
        {(["amma", "other"] as const).map((s) => (
          <button
            key={s}
            type="button"
            className={cn("btn flex-1 justify-center", side === s ? "btn-primary" : "btn-ghost")}
            onClick={() => setSide(s)}
          >
            {s === "amma" ? "Amma's tablet" : "The other phone"}
          </button>
        ))}
      </div>
      {visitor ? (
        <div className="relative grid items-start gap-6 lg:grid-cols-[1.15fr_1fr]">
          <Crossing trip={trip} />
          <section className={cn("panel min-w-0 p-5", side !== "amma" && "hidden lg:block")} aria-label="Amma's tablet">
            <AmmaScreen prompt={prompt} onEvent={onAmma} />
          </section>
          <section className={cn("panel min-w-0 p-5", side !== "other" && "hidden lg:block")} aria-label="The other phone">
            <div className="no-print mb-4 flex flex-wrap gap-2" role="group" aria-label="Whose phone">
              {(["rahul", "priya", "lakshmi"] as const).map((p) => (
                <button
                  key={p}
                  type="button"
                  aria-pressed={other === p}
                  className={cn("chip chip-say cursor-pointer", other === p && "border-ink bg-paper-sunk")}
                  onClick={() => setOther(p)}
                >
                  <Portrait who={p} size={28} />
                  {NAMES[p]}
                </button>
              ))}
            </div>
            {other === "lakshmi" ? <HelperScreen /> : <FamilyScreen key={other} as={other} draft={draft} onAnswered={onAnswered} />}
          </section>
        </div>
      ) : (
        !error && <p className="text-ink-soft">Setting up your private copy…</p>
      )}
    </AppShell>
  );
}
