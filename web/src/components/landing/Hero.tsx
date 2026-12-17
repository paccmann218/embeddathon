"use client";

import { motion } from "framer-motion";
import Link from "next/link";
import { LivingRoom } from "@/components/art/LivingRoom";
import { ArrowRight } from "@/components/ui/Icon";

const rise = (delay: number) => ({
  initial: { opacity: 0, y: 22 },
  animate: { opacity: 1, y: 0 },
  transition: { duration: 0.85, delay, ease: [0.22, 1, 0.36, 1] as const },
});

export function Hero() {
  return (
    <section className="hero-stage relative overflow-hidden">
      <div className="hero-grid pointer-events-none absolute inset-0" aria-hidden />
      <div className="hero-wrap">
        <div className="relative z-10">
          <motion.h1
            className="display m-0 text-[clamp(2rem,9.2vw,4.4rem)] leading-[0.98] lg:text-[clamp(2.4rem,4vw,3.75rem)]"
            {...rise(0.05)}
          >
            Amma asks.
            <br />
            <span className="text-alert">The family remembers.</span>
          </motion.h1>
          <motion.p className="m-0 mt-7 max-w-[40ch] text-[clamp(1.05rem,1.4vw,1.22rem)] leading-relaxed text-ink-soft" {...rise(0.16)}>
            She speaks Hindi. Her son writes in English. Her helper writes in Kannada. Suraksha ties it all into one memory, and every
            answer is something a real person said.
          </motion.p>
          <motion.div className="mt-9 flex flex-wrap items-center gap-3" {...rise(0.26)}>
            <Link href="/demo/" className="btn btn-primary btn-lg btn-glow">
              Try it as Amma <ArrowRight size={20} />
            </Link>
            <a href="#story" className="btn btn-ghost btn-lg">
              See the story
            </a>
          </motion.div>
          <motion.p className="m-0 mt-4 text-[0.95rem] text-ink-soft" {...rise(0.34)}>
            No sign-in. You get your own copy of a made-up family.
          </motion.p>
        </div>
        <motion.div
          initial={{ opacity: 0, scale: 0.97 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 1.1, delay: 0.12, ease: [0.22, 1, 0.36, 1] }}
        >
          <LivingRoom />
        </motion.div>
      </div>
    </section>
  );
}
