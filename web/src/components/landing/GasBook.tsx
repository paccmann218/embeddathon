"use client";

import { motion, useInView, useMotionValue, useReducedMotion, useScroll, useSpring } from "framer-motion";
import { useRef, type ReactNode } from "react";
import { Portrait, Wave } from "@/components/art/People";
import { stretch, useSize } from "@/lib/useSize";

const EASE = [0.22, 1, 0.36, 1] as const;
const THREAD = "M50 0C96 90 4 170 50 250C96 330 96 420 50 500C4 580 4 670 50 750C96 830 96 910 50 1000";

/** Each scene plays once, when it scrolls into view. */
function Scene({ children }: { children: (on: boolean) => ReactNode }) {
  const ref = useRef<HTMLDivElement>(null);
  const seen = useInView(ref, { once: true, margin: "-25% 0px -25% 0px" });
  const still = useReducedMotion();
  return (
    <div ref={ref} className="scene">
      {children(seen || Boolean(still))}
    </div>
  );
}

const Asking = (on: boolean) => (
  <div className="flex items-end gap-4">
    <motion.div animate={{ y: on ? 0 : 24, opacity: on ? 1 : 0 }} transition={{ duration: 0.7, ease: EASE }}>
      <Portrait who="parent" size={132} ring />
    </motion.div>
    <motion.p
      lang="hi"
      className="scene-bubble"
      initial={false}
      animate={{ scale: on ? 1 : 0.7, opacity: on ? 1 : 0 }}
      style={{ transformOrigin: "0% 100%" }}
      transition={{ duration: 0.55, delay: on ? 0.35 : 0, ease: EASE }}
    >
      गैस की किताब कहाँ रखी है?
    </motion.p>
  </div>
);

const EmptyDrawer = (on: boolean) => (
  <svg viewBox="0 0 320 230" className="w-full max-w-[340px]" aria-hidden>
    <rect x="46" y="54" width="228" height="156" rx="12" fill="#7d3b2e" />
    <rect x="60" y="68" width="200" height="54" rx="6" fill="#5c281f" />
    <motion.g initial={false} animate={{ y: on ? 26 : 0 }} transition={{ duration: 0.9, delay: 0.15, ease: EASE }}>
      <path d="M66 74h188l14 34H52Z" fill="#3f1c15" />
      <path d="M78 80h164l9 22H69Z" fill="#2a120d" />
      <rect x="50" y="106" width="220" height="42" rx="6" fill="#a2594a" />
      <rect x="140" y="121" width="40" height="9" rx="4.5" fill="#f2c14e" />
    </motion.g>
    <rect x="60" y="180" width="200" height="22" rx="6" fill="#6b3025" />
    <motion.path
      d="M137 62c0-34 47-34 47-4 0 21-23 20-23 41"
      fill="none"
      stroke="var(--alert)"
      strokeWidth="6"
      strokeLinecap="round"
      initial={false}
      animate={{ pathLength: on ? 1 : 0, opacity: on ? 1 : 0, y: -14 }}
      transition={{ duration: 0.9, delay: on ? 0.75 : 0, ease: EASE }}
    />
    <motion.circle
      cx="161"
      cy="101"
      r="5"
      fill="var(--alert)"
      initial={false}
      animate={{ scale: on ? 1 : 0 }}
      transition={{ type: "spring", stiffness: 400, damping: 14, delay: on ? 1.5 : 0 }}
    />
  </svg>
);

const Recording = (on: boolean) => (
  <svg viewBox="0 0 320 250" className="w-full max-w-[340px]" aria-hidden>
    <motion.g initial={false} animate={{ y: on ? 0 : 40, opacity: on ? 1 : 0 }} transition={{ duration: 0.8, ease: EASE }}>
      <rect x="98" y="10" width="124" height="232" rx="22" fill="#2f1d17" />
      <rect x="106" y="20" width="108" height="212" rx="15" fill="#fdf6ea" />
      <rect x="142" y="26" width="36" height="7" rx="3.5" fill="#2f1d17" />
      <rect x="118" y="50" width="84" height="42" rx="10" fill="#f6e2c8" />
      <path d="M128 64h62M128 76h40" stroke="#b48a66" strokeWidth="5" strokeLinecap="round" />
      <g className={on ? "rec-wave" : undefined} stroke="var(--alert)" strokeWidth="5" strokeLinecap="round">
        {[126, 138, 150, 162, 174, 186, 198].map((x, i) => {
          const h = [10, 22, 14, 30, 18, 26, 9][i];
          return <path key={x} d={`M${x} ${130 - h / 2}v${h}`} style={{ animationDelay: `${i * 90}ms` }} />;
        })}
      </g>
      <circle className={on ? "rec-ring" : undefined} cx="160" cy="192" r="22" fill="var(--alert)" opacity=".2" />
      <circle cx="160" cy="192" r="22" fill="var(--alert)" />
      <rect x="154" y="180" width="12" height="17" rx="6" fill="#fff" />
      <path d="M149 192a11 11 0 0 0 22 0M160 203v5" stroke="#fff" strokeWidth="2.6" fill="none" strokeLinecap="round" />
    </motion.g>
  </svg>
);

const Hearing = (on: boolean) => (
  <div className="flex flex-col items-center gap-4">
    <div className="flex items-center gap-3">
      <Portrait who="rahul" size={84} ring />
      <svg viewBox="0 0 150 60" width="150" aria-hidden>
        <motion.path
          d="M4 30C34 4 46 4 62 30s10 24-2 20 2-30 18-26 12 26 30 18 20-12 38-12"
          fill="none"
          stroke="var(--alert)"
          strokeWidth="4"
          strokeLinecap="round"
          initial={false}
          animate={{ pathLength: on ? 1 : 0 }}
          transition={{ duration: 1.3, ease: EASE }}
        />
      </svg>
      <Portrait who="parent" size={84} ring />
    </div>
    <motion.div
      className="scene-voice"
      initial={false}
      animate={{ opacity: on ? 1 : 0, y: on ? 0 : 12 }}
      transition={{ duration: 0.6, delay: on ? 0.9 : 0, ease: EASE }}
    >
      <Wave bars={28} playing={on} />
      <span>Rahul&apos;s own voice</span>
    </motion.div>
  </div>
);

const MOMENTS: { title: string; text: string; art: (on: boolean) => ReactNode }[] = [
  { title: "She asks", text: "In Hindi, in her own words, on the tablet beside her chair.", art: Asking },
  {
    title: "It doesn't guess",
    text: "Nobody has told Suraksha where the gas book is. So it says so, and offers to ask Rahul. He isn't asked until she says yes.",
    art: EmptyDrawer,
  },
  { title: "Rahul answers once", text: "He types a line in English from Pune, and records it for her in Hindi.", art: Recording },
  {
    title: "She hears her son",
    text: "Next time she asks in different words. Suraksha finds his answer by meaning and plays his voice, exactly as he said it.",
    art: Hearing,
  },
];

export function GasBook() {
  const track = useRef<HTMLDivElement>(null);
  const { scrollYProgress } = useScroll({ target: track, offset: ["start 65%", "end 60%"] });
  const drawn = useSpring(scrollYProgress, { stiffness: 90, damping: 26 });
  const whole = useMotionValue(1);
  const lane = useRef<HTMLDivElement>(null);
  const { w, h } = useSize(lane);
  const thread = stretch(THREAD, w / 100, h / 1000);
  const still = useReducedMotion();
  return (
    <section id="story" className="relative px-[clamp(20px,5vw,64px)] py-[clamp(72px,12vh,128px)]">
      <div className="mx-auto max-w-[1080px]">
        <h2 className="display m-0 max-w-[14ch] text-[clamp(2rem,4.6vw,3.5rem)]">Where is the gas book?</h2>
        <div ref={track} className="relative mt-14">
          <div ref={lane} className="story-thread" aria-hidden>
            <svg viewBox={`0 0 ${w || 1} ${h || 1}`} className="h-full w-full overflow-visible">
              <path d={thread} className="story-ghost" />
              <motion.path d={thread} className="story-line" style={{ pathLength: still ? whole : drawn }} />
            </svg>
          </div>
          <ol className="m-0 flex list-none flex-col gap-[clamp(48px,9vh,96px)] p-0">
            {MOMENTS.map((m, i) => (
              <li key={m.title} className={i % 2 ? "moment is-right" : "moment"}>
                <Scene>{m.art}</Scene>
                <div className="moment-copy">
                  <h3 className="m-0 text-[clamp(1.35rem,2.4vw,1.75rem)] font-bold tracking-[-0.02em]">{m.title}</h3>
                  <p className="m-0 mt-2.5 max-w-[38ch] text-[1.05rem] leading-relaxed text-ink-soft">{m.text}</p>
                </div>
              </li>
            ))}
          </ol>
        </div>
      </div>
    </section>
  );
}
