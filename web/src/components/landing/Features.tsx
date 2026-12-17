"use client";

import { AnimatePresence, motion, useInView, useReducedMotion } from "framer-motion";
import { useEffect, useRef, useState, type PointerEvent, type ReactNode } from "react";
import { Portrait } from "@/components/art/People";
import { Reveal } from "@/components/Reveal";
import { cn } from "@/lib/utils";

const EASE = [0.22, 1, 0.36, 1] as const;

/** A card that leans towards the pointer and tells its drawing when it is on screen. */
function Card({
  title,
  text,
  className,
  children,
}: {
  title: string;
  text: string;
  className?: string;
  children: (on: boolean) => ReactNode;
}) {
  const ref = useRef<HTMLElement>(null);
  const on = useInView(ref, { margin: "-18% 0px -18% 0px" });
  const still = useReducedMotion();
  const lean = (e: PointerEvent<HTMLElement>) => {
    if (still || e.pointerType !== "mouse" || !ref.current) return;
    const box = ref.current.getBoundingClientRect();
    ref.current.style.setProperty("--rx", `${((e.clientY - box.top) / box.height - 0.5) * -5}deg`);
    ref.current.style.setProperty("--ry", `${((e.clientX - box.left) / box.width - 0.5) * 6}deg`);
  };
  const rest = () => {
    ref.current?.style.setProperty("--rx", "0deg");
    ref.current?.style.setProperty("--ry", "0deg");
  };
  return (
    <article ref={ref} className={cn("feature", className)} onPointerMove={lean} onPointerLeave={rest}>
      <div className="feature-art">{children(on || Boolean(still))}</div>
      <div className="feature-copy">
        <h3 className="m-0 text-[1.3rem] font-bold tracking-[-0.02em]">{title}</h3>
        <p className="m-0 mt-2 leading-relaxed text-ink-soft">{text}</p>
      </div>
    </article>
  );
}

const NOTE = [
  { lang: "kn", name: "Lakshmi writes", text: "ಅವರು ಮಧ್ಯಾಹ್ನದ ಊಟ ಮಾಡಲಿಲ್ಲ.", who: "lakshmi" },
  { lang: "en", name: "Rahul reads", text: "She did not eat lunch.", who: "rahul" },
  { lang: "hi", name: "Amma reads", text: "उन्होंने दोपहर का खाना नहीं खाया।", who: "parent" },
] as const;

function CareNote({ on }: { on: boolean }) {
  const [i, setI] = useState(0);
  const still = useReducedMotion();
  useEffect(() => {
    if (!on || still) return;
    const timer = window.setInterval(() => setI((n) => (n + 1) % NOTE.length), 2300);
    return () => window.clearInterval(timer);
  }, [on, still]);
  const now = NOTE[i];
  return (
    <div className="note-paper">
      <AnimatePresence mode="wait" initial={false}>
        <motion.div
          key={now.lang}
          className="flex items-center gap-4"
          initial={{ opacity: 0, rotateX: -60, y: 10 }}
          animate={{ opacity: 1, rotateX: 0, y: 0 }}
          exit={{ opacity: 0, rotateX: 50, y: -10 }}
          transition={{ duration: 0.38, ease: EASE }}
        >
          <Portrait who={now.who} size={62} />
          <div>
            <span className="text-[0.88rem] text-ink-soft">{now.name}</span>
            <p lang={now.lang} className="m-0 mt-0.5 text-[clamp(1.1rem,2vw,1.45rem)] font-semibold leading-snug">
              {now.text}
            </p>
          </div>
        </motion.div>
      </AnimatePresence>
      <div className="mt-5 flex gap-1.5" aria-hidden>
        {NOTE.map((n, j) => (
          <span
            key={n.lang}
            className={cn("h-1.5 rounded-full transition-all duration-300", j === i ? "w-8 bg-alert" : "w-3 bg-line-strong")}
          />
        ))}
      </div>
    </div>
  );
}

function PillStrip({ on }: { on: boolean }) {
  return (
    <svg viewBox="0 0 280 180" className="w-full max-w-[300px]" aria-hidden>
      <rect x="14" y="22" width="252" height="136" rx="18" fill="#e9ddcb" />
      <rect x="14" y="22" width="252" height="136" rx="18" fill="none" stroke="#cfbda3" strokeWidth="2" />
      {Array.from({ length: 8 }, (_, i) => {
        const x = 50 + (i % 4) * 60;
        const y = 62 + Math.floor(i / 4) * 56;
        const taken = i < 5;
        return (
          <g key={i}>
            <circle cx={x} cy={y} r="21" fill="#fffaf2" stroke="#d5c4ab" strokeWidth="2" />
            <motion.g
              initial={false}
              animate={{ scale: taken && on ? 0 : 1, opacity: taken && on ? 0 : 1 }}
              transition={{ delay: on ? 0.2 + i * 0.16 : 0, duration: 0.25 }}
              style={{ transformOrigin: `${x}px ${y}px` }}
            >
              <circle cx={x} cy={y} r="13" fill={i % 2 ? "#d9772f" : "var(--alert)"} />
              <path d={`M${x - 8} ${y}h16`} stroke="#fff" strokeWidth="2" opacity=".6" />
            </motion.g>
            {taken && (
              <motion.path
                d={`M${x - 9} ${y + 1}l6 6 12-13`}
                fill="none"
                stroke="var(--ok)"
                strokeWidth="4.5"
                strokeLinecap="round"
                strokeLinejoin="round"
                initial={false}
                animate={{ pathLength: on ? 1 : 0, opacity: on ? 1 : 0 }}
                transition={{ delay: on ? 0.32 + i * 0.16 : 0, duration: 0.3 }}
              />
            )}
          </g>
        );
      })}
    </svg>
  );
}

function ReadyCard({ on }: { on: boolean }) {
  const lines = [
    { y: 74, icon: "M0 0a6 6 0 1 1 9 5l10 10-3 3-2-2-3 3-3-3 2-2-5-5a6 6 0 0 1-5-9Z", w: 92 },
    { y: 112, icon: "M2 8h5V3h6v5h5v6h-5v5H7v-5H2Z", w: 118 },
    { y: 150, icon: "M3 2c4 14 8 18 16 17l-1-6-5-1-2 2-5-6 2-2-1-5Z", w: 74 },
  ];
  return (
    <svg viewBox="0 0 280 200" className="w-full max-w-[300px]" aria-hidden>
      <motion.g
        initial={false}
        animate={{ rotate: on ? -3 : -9, y: on ? 0 : 16 }}
        transition={{ duration: 0.8, ease: EASE }}
        style={{ transformOrigin: "140px 100px" }}
      >
        <rect x="30" y="14" width="220" height="172" rx="16" fill="#fffaf2" stroke="#e3cfb4" strokeWidth="2" />
        <path d="M30 30a16 16 0 0 1 16-16h188a16 16 0 0 1 16 16v20H30Z" fill="var(--alert)" />
        <path
          className={on ? "ecg" : undefined}
          d="M48 33h38l6-10 9 20 8-14 5 4h44"
          fill="none"
          stroke="#fff"
          strokeWidth="3"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        {lines.map((l, i) => (
          <g key={l.y}>
            <path
              d={l.icon}
              transform={`translate(48 ${l.y - 4}) scale(.95)`}
              fill="none"
              stroke="#7d3b2e"
              strokeWidth="2.2"
              strokeLinejoin="round"
            />
            <motion.path
              d={`M82 ${l.y + 6}h${l.w}`}
              stroke="#d8b894"
              strokeWidth="9"
              strokeLinecap="round"
              initial={false}
              animate={{ pathLength: on ? 1 : 0, opacity: on ? 1 : 0 }}
              transition={{ duration: 0.5, delay: on ? 0.3 + i * 0.2 : 0, ease: EASE }}
            />
            <motion.g
              initial={false}
              animate={{ scale: on ? 1 : 0 }}
              transition={{ type: "spring", stiffness: 420, damping: 18, delay: on ? 0.65 + i * 0.2 : 0 }}
              style={{ transformOrigin: `224px ${l.y + 6}px` }}
            >
              <circle cx="224" cy={l.y + 6} r="11" fill="var(--ok)" />
              <path
                d={`M219 ${l.y + 6}l4 4 7-8`}
                fill="none"
                stroke="#fff"
                strokeWidth="2.6"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </motion.g>
          </g>
        ))}
      </motion.g>
    </svg>
  );
}

const DOTS = Array.from({ length: 18 }, (_, i) => {
  const column = [0, 1, 2, 0, 3, 1, 0, 2, 0, 1, 3, 0, 1, 2, 0, 3, 1, 0][i];
  return { column, loose: { x: 18 + ((i * 67) % 250), y: 18 + ((i * 41) % 130) } };
});

function Sorting({ on }: { on: boolean }) {
  const placed = [0, 0, 0, 0];
  const hue = ["var(--alert)", "#d9952c", "#6f7f35", "#8d3f5b"];
  const names = ["Pain", "Sleep", "Food", "Mood"];
  return (
    <svg viewBox="0 0 280 200" className="w-full max-w-[320px]" aria-hidden>
      {names.map((n, c) => (
        <g key={n}>
          <path d={`M${18 + c * 66} 170h46`} stroke="#cfbda3" strokeWidth="3" strokeLinecap="round" />
          <text x={41 + c * 66} y="191" textAnchor="middle" fontSize="13" fontWeight="600" fill="#6b5547">
            {n}
          </text>
        </g>
      ))}
      {DOTS.map((d, i) => {
        const row = placed[d.column]++;
        const home = { x: 41 + d.column * 66, y: 155 - row * 20 };
        const to = on ? home : d.loose;
        return (
          <motion.rect
            key={i}
            width="38"
            height="14"
            rx="7"
            fill={hue[d.column]}
            initial={false}
            animate={{ x: to.x - 19, y: to.y - 7, opacity: on ? 1 : 0.55 }}
            transition={{ type: "spring", stiffness: 120, damping: 17, delay: on ? i * 0.035 : 0 }}
          />
        );
      })}
    </svg>
  );
}

export function Features() {
  return (
    <section className="border-y border-line bg-paper-deep px-[clamp(20px,5vw,64px)] py-[clamp(72px,12vh,128px)]">
      <div className="mx-auto max-w-[1180px]">
        <Reveal>
          <h2 className="display m-0 max-w-[18ch] text-[clamp(2rem,4.6vw,3.5rem)]">The small things a family carries.</h2>
        </Reveal>
        <div className="mt-12 grid gap-5 md:grid-cols-6">
          <Card
            className="md:col-span-4"
            title="Care notes everyone can read"
            text="Lakshmi writes in Kannada and taps the sentence she means. Everyone else reads that same sentence in their own language."
          >
            {(on) => <CareNote on={on} />}
          </Card>
          <Card
            className="md:col-span-2"
            title="“Did I take my tablet?”"
            text="Answered only from the medicine log. Nothing is added without her tap."
          >
            {(on) => <PillStrip on={on} />}
          </Card>
          <Card
            className="md:col-span-3"
            title="An emergency card, ready beforehand"
            text="Family confirms the spare key, allergies and doctor on a calm day. If a fact is missing, the card says so."
          >
            {(on) => <ReadyCard on={on} />}
          </Card>
          <Card
            className="md:col-span-3"
            title="One page for the doctor"
            text="Thirty days of notes sorted by topic, in the family's own words. No summary, no diagnosis."
          >
            {(on) => <Sorting on={on} />}
          </Card>
        </div>
      </div>
    </section>
  );
}
