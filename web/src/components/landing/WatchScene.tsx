"use client";

import { Reveal } from "@/components/Reveal";
import { WatchMockup } from "./WatchMockup";

const POINTS = [
  ["She is asked first", "Family hears only if she needs someone, or doesn't answer."],
  ["Fixed words, no model", "After a possible fall, nothing waits for AI."],
  ["Silence counts", "Two minutes without an answer, and her children are told."],
  ["One tap is enough", "“I'm okay” closes it, with no conversation."],
];

export function WatchScene() {
  return (
    <section className="relative overflow-hidden px-[clamp(20px,5vw,64px)] py-[clamp(80px,14vh,136px)]">
      <div className="dot-bg pointer-events-none absolute inset-0 opacity-45" aria-hidden />
      <div className="relative mx-auto grid max-w-[1180px] items-center gap-16 lg:grid-cols-[0.9fr_1.1fr] lg:gap-20">
        <Reveal className="relative flex justify-center py-6">
          <div className="ws-glow" aria-hidden />
          <div className="ws-ring" aria-hidden />
          <div className="ws-ring ws-ring-2" aria-hidden />
          <WatchMockup />
        </Reveal>
        <div>
          <Reveal>
            <h2 className="display m-0 text-[clamp(2rem,4.4vw,3.2rem)]">If she falls, it asks her first.</h2>
            <p className="m-0 mt-6 max-w-[46ch] text-[1.08rem] leading-relaxed text-ink-soft">
              Suraksha began on the wrist, and that rule came with it: she stays in charge of who is told. Tap the watch to see the question
              she gets.
            </p>
          </Reveal>
          <Reveal delay={0.1}>
            <ul className="m-0 mt-9 grid list-none gap-3 p-0 sm:grid-cols-2">
              {POINTS.map(([title, text]) => (
                <li key={title} className="panel-sunk lift px-5 py-4">
                  <div className="font-semibold">{title}</div>
                  <div className="mt-1 text-[0.95rem] leading-snug text-ink-soft">{text}</div>
                </li>
              ))}
            </ul>
          </Reveal>
        </div>
      </div>
    </section>
  );
}
