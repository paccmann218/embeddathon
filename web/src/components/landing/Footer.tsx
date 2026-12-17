"use client";

import { motion, useInView, useReducedMotion } from "framer-motion";
import Link from "next/link";
import { useRef } from "react";
import { Portrait, type Person } from "@/components/art/People";
import { ArrowRight } from "@/components/ui/Icon";
import { BrandMark } from "@/components/ui/BrandMark";
import { stretch, useSize } from "@/lib/useSize";

const TIE =
  "M-400 90C-200 10 -60 20 0 70C60 120 90 56 125 56C170 56 210 120 250 80C290 40 330 56 375 56C420 56 470 -10 500 30C530 70 580 56 625 56C670 56 720 120 750 80C780 40 820 56 875 56C940 56 980 130 1060 80C1140 30 1250 20 1400 60";

const FAMILY: { who: Person; name: string; speaks: string }[] = [
  { who: "lakshmi", name: "Lakshmi", speaks: "writes in Kannada" },
  { who: "parent", name: "Amma", speaks: "speaks Hindi" },
  { who: "rahul", name: "Rahul", speaks: "writes in English" },
  { who: "priya", name: "Priya", speaks: "writes in English" },
];

export function Footer() {
  const ref = useRef<HTMLDivElement>(null);
  const seen = useInView(ref, { once: true, margin: "-80px" });
  const tie = useRef<HTMLDivElement>(null);
  const { w } = useSize(tie);
  const still = useReducedMotion();
  const on = seen || Boolean(still);
  return (
    <footer className="night relative overflow-hidden px-[clamp(20px,5vw,64px)] pb-10 pt-[clamp(80px,14vh,140px)]">
      <div ref={ref} className="mx-auto max-w-[1180px]">
        <div ref={tie} className="family-tie">
          <svg
            viewBox={`0 0 ${w || 1} 120`}
            className="absolute inset-x-0 top-0 hidden h-[120px] w-full overflow-visible sm:block"
            aria-hidden
          >
            <motion.path
              d={stretch(TIE, w / 1000, 1)}
              fill="none"
              stroke="#ff6a4d"
              strokeWidth="3.5"
              strokeLinecap="round"
              initial={false}
              animate={{ pathLength: on ? 1 : 0 }}
              transition={{ duration: 2.1, ease: [0.22, 1, 0.36, 1] }}
            />
          </svg>
          {FAMILY.map((f, i) => (
            <motion.div
              key={f.who}
              className="relative flex flex-col items-center text-center"
              initial={false}
              animate={{ opacity: on ? 1 : 0, y: on ? 0 : 20 }}
              transition={{ duration: 0.6, delay: on ? 0.25 + i * 0.16 : 0, ease: [0.22, 1, 0.36, 1] }}
            >
              <Portrait who={f.who} size={112} ring />
              <strong className="mt-4 text-[1.1rem]">{f.name}</strong>
              <span className="text-[0.95rem] opacity-75">{f.speaks}</span>
            </motion.div>
          ))}
        </div>
        <h2 className="display mx-auto mb-0 mt-16 max-w-[18ch] text-center text-[clamp(2.2rem,5.4vw,4.2rem)]">
          Ask something only your family would know.
        </h2>
        <div className="mt-10 flex justify-center">
          <Link href="/demo/" className="btn btn-lg btn-paper">
            Try it as Amma <ArrowRight size={20} />
          </Link>
        </div>
        <div className="mt-20 flex flex-col items-center justify-between gap-5 border-t border-white/15 pt-8 text-center sm:flex-row sm:text-left">
          <BrandMark className="!text-inherit" />
          <p className="m-0 max-w-[56ch] text-[0.95rem] opacity-75">
            Param 2 Embedding by BharatGen is the only AI model in this product. It finds meaning; it never writes text.
          </p>
        </div>
      </div>
    </footer>
  );
}
