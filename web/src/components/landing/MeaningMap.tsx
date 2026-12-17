"use client";

import { motion, useInView, useReducedMotion } from "framer-motion";
import { useEffect, useRef, useState } from "react";
import { Reveal } from "@/components/Reveal";
import { useSize } from "@/lib/useSize";
import { cn } from "@/lib/utils";

interface Star {
  text: string;
  lang: string;
  name: string;
  x: number;
  y: number;
}
interface Cluster {
  id: string;
  label: string;
  hue: string;
  note: Star;
  asks: Star[];
}

// Positions are drawn by hand to explain the idea. They are not output from the model.
const CLUSTERS: Cluster[] = [
  {
    id: "key",
    label: "The spare key",
    hue: "var(--alert)",
    note: { text: "The spare key is with Sunita aunty.", lang: "en", name: "Note", x: 23, y: 37 },
    asks: [
      { text: "चाबी कहाँ है?", lang: "hi", name: "Hindi", x: 9, y: 17 },
      { text: "ಕೀಲಿ ಎಲ್ಲಿದೆ?", lang: "kn", name: "Kannada", x: 37, y: 15 },
      { text: "சாவி எங்கே?", lang: "ta", name: "Tamil", x: 8, y: 57 },
      { text: "চাবি কোথায়?", lang: "bn", name: "Bengali", x: 33, y: 60 },
    ],
  },
  {
    id: "visit",
    label: "Priya's visit",
    hue: "#b0701a",
    note: { text: "ಪ್ರಿಯಾ ಶನಿವಾರ ಬರುತ್ತಾಳೆ.", lang: "kn", name: "Note", x: 76, y: 30 },
    asks: [
      { text: "When is Priya coming?", lang: "en", name: "English", x: 60, y: 12 },
      { text: "प्रिया कब आएगी?", lang: "hi", name: "Hindi", x: 91, y: 14 },
      { text: "प्रिया कधी येणार?", lang: "mr", name: "Marathi", x: 91, y: 46 },
    ],
  },
  {
    id: "knee",
    label: "Her knee",
    hue: "#5d6d2c",
    note: { text: "उनके घुटने में दर्द है।", lang: "hi", name: "Note", x: 60, y: 75 },
    asks: [
      { text: "Is her knee hurting?", lang: "en", name: "English", x: 44, y: 89 },
      { text: "ಮೊಣಕಾಲು ನೋಯುತ್ತಿದೆಯೇ?", lang: "kn", name: "Kannada", x: 80, y: 90 },
      { text: "മുട്ട് വേദനയുണ്ടോ?", lang: "ml", name: "Malayalam", x: 80, y: 63 },
    ],
  },
];

const DUST = Array.from({ length: 46 }, (_, i) => ({
  x: (i * 37.7) % 100,
  y: (i * 61.3) % 100,
  r: 1 + ((i * 7) % 3) * 0.6,
  d: (i % 9) * 0.4,
}));

const curve = (from: Star, to: Star, w: number, h: number) => {
  const a = { x: (from.x / 100) * w, y: (from.y / 100) * h };
  const b = { x: (to.x / 100) * w, y: (to.y / 100) * h };
  const mx = (a.x + b.x) / 2 + (b.y - a.y) * 0.22;
  const my = (a.y + b.y) / 2 - (b.x - a.x) * 0.22;
  return `M${a.x} ${a.y}Q${mx} ${my} ${b.x} ${b.y}`;
};

export function MeaningMap() {
  const box = useRef<HTMLDivElement>(null);
  const seen = useInView(box, { margin: "-120px" });
  const still = useReducedMotion();
  const { w, h } = useSize(box);
  const [active, setActive] = useState(0);
  const [held, setHeld] = useState(false);

  useEffect(() => {
    if (!seen || held || still) return;
    const timer = window.setInterval(() => setActive((n) => (n + 1) % CLUSTERS.length), 3800);
    return () => window.clearInterval(timer);
  }, [seen, held, still]);

  return (
    <section id="meaning" className="night relative overflow-hidden px-[clamp(20px,5vw,64px)] py-[clamp(72px,12vh,128px)]">
      <div className="mx-auto max-w-[1180px]">
        <Reveal className="flex flex-wrap items-end justify-between gap-8">
          <h2 className="display m-0 max-w-[15ch] text-[clamp(2rem,4.6vw,3.5rem)]">Seven languages. One meaning.</h2>
          <p className="m-0 max-w-[44ch] text-[1.05rem] leading-relaxed opacity-80">
            Param 2 Embedding places sentences that mean the same thing close together, whatever language they are in. A question finds its
            answer by being near it.
          </p>
        </Reveal>

        <div className="mt-10 flex flex-wrap gap-2" role="group" aria-label="Choose a group of sentences">
          {CLUSTERS.map((c, i) => (
            <button
              key={c.id}
              type="button"
              aria-pressed={active === i}
              className={cn("star-chip", active === i && "is-on")}
              onClick={() => {
                setActive(i);
                setHeld(true);
              }}
            >
              {c.label}
            </button>
          ))}
        </div>

        <div ref={box} className="sky mt-5">
          <svg viewBox={`0 0 ${w || 1} ${h || 1}`} className="absolute inset-0 h-full w-full" aria-hidden>
            {CLUSTERS.map((c, i) =>
              c.asks.map((a, j) => (
                <motion.path
                  key={`${c.id}-${j}`}
                  d={curve(a, c.note, w, h)}
                  fill="none"
                  stroke="#ff6a4d"
                  strokeWidth="2.4"
                  strokeLinecap="round"
                  initial={false}
                  animate={{ pathLength: active === i && (seen || still) ? 1 : 0, opacity: active === i ? 1 : 0 }}
                  transition={{ duration: active === i ? 0.95 : 0.25, delay: active === i ? j * 0.14 : 0, ease: [0.22, 1, 0.36, 1] }}
                />
              )),
            )}
          </svg>
          {DUST.map((d, i) => (
            <i
              key={i}
              className="dust"
              style={{ left: `${d.x}%`, top: `${d.y}%`, width: d.r * 2, height: d.r * 2, animationDelay: `${d.d}s` }}
            />
          ))}
          {CLUSTERS.map((c, i) =>
            [c.note, ...c.asks].map((s, j) => (
              <button
                key={`${c.id}-${s.text}`}
                type="button"
                className={cn("star", j === 0 && "is-note", active === i && "is-on")}
                style={{ left: `${s.x}%`, top: `${s.y}%` }}
                onPointerEnter={() => {
                  setActive(i);
                  setHeld(true);
                }}
                onFocus={() => {
                  setActive(i);
                  setHeld(true);
                }}
                onClick={() => setActive(i)}
              >
                <span lang={s.lang}>{s.text}</span>
                <small>{s.name}</small>
              </button>
            )),
          )}
        </div>
        <p className="m-0 mt-4 text-[0.88rem] opacity-70">
          Drawn by hand to explain the idea. For real matches and their scores, open “Why this answer?” in the demo.
        </p>
      </div>
    </section>
  );
}
