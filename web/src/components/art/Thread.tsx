"use client";

import { motion, useReducedMotion } from "framer-motion";
import { useEffect, useState } from "react";
import { cn } from "@/lib/utils";

const PATH = "M6 92C34 20 66 22 84 58S60 116 66 76 120 12 174 46";

/** A question or an answer crossing between two screens in the demo. Plays once per trip. */
export function Crossing({ trip }: { trip: { id: number; back: boolean } | null }) {
  const still = useReducedMotion();
  const [live, setLive] = useState(false);
  useEffect(() => {
    if (!trip) return;
    setLive(true);
    const timer = window.setTimeout(() => setLive(false), 2600);
    return () => window.clearTimeout(timer);
  }, [trip]);
  if (!trip || still) return null;
  return (
    <motion.svg
      key={trip.id}
      className="tie hidden lg:block"
      viewBox="0 0 180 120"
      initial={{ opacity: 1 }}
      animate={{ opacity: live ? 1 : 0 }}
      transition={{ duration: 0.5 }}
      aria-hidden
    >
      <motion.path
        d={PATH}
        fill="none"
        stroke="var(--alert)"
        strokeWidth="4"
        strokeLinecap="round"
        initial={{ pathLength: 0, pathOffset: trip.back ? 1 : 0 }}
        animate={{ pathLength: 1, pathOffset: 0 }}
        transition={{ duration: 1.2, ease: [0.22, 1, 0.36, 1] }}
      />
      <circle r="9" fill="var(--alert)" stroke="var(--card)" strokeWidth="3">
        <animateMotion
          dur="1.3s"
          begin="indefinite"
          fill="freeze"
          calcMode="spline"
          keyTimes="0;1"
          keySplines=".22 1 .36 1"
          keyPoints={trip.back ? "1;0" : "0;1"}
          path={PATH}
          ref={(node: SVGAnimateMotionElement | null) => node?.beginElement()}
        />
      </circle>
    </motion.svg>
  );
}

/** Where you are in the tour: knots on a thread. */
export function Knots({ step, total }: { step: number; total: number }) {
  return (
    <div className="knots" aria-hidden>
      <span className="knots-line" style={{ transform: `scaleX(${step / (total - 1)})` }} />
      {Array.from({ length: total }, (_, i) => (
        <i key={i} className={cn(i <= step && "is-tied", i === step && "is-now")} />
      ))}
    </div>
  );
}

export function Thinking({ children }: { children: string }) {
  return (
    <p className="think m-0 text-ink-soft">
      <svg width="52" height="22" viewBox="0 0 52 22" aria-hidden>
        <path d="M2 11C10 1 18 1 22 11s10 10 8 2 6-13 20-2" fill="none" stroke="var(--alert)" strokeWidth="3" strokeLinecap="round" />
      </svg>
      {children}
    </p>
  );
}
