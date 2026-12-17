"use client";

import { motion, useReducedMotion, useScroll, useSpring } from "framer-motion";
import Link from "next/link";
import { useEffect, useState } from "react";
import { BrandMark } from "@/components/ui/BrandMark";
import { cn } from "@/lib/utils";

export function Nav() {
  const [scrolled, setScrolled] = useState(false);
  const { scrollYProgress } = useScroll();
  const spring = useSpring(scrollYProgress, { stiffness: 120, damping: 28 });
  const still = useReducedMotion();

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 18);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  return (
    <header
      className={cn(
        "fixed inset-x-0 top-0 z-50 border-b transition-[background,border-color,backdrop-filter] duration-300",
        scrolled ? "border-line bg-paper/95 backdrop-blur-xl" : "border-transparent",
      )}
    >
      <div className="mx-auto flex max-w-[1240px] items-center justify-between px-[clamp(20px,5vw,64px)] py-4">
        <BrandMark />
        <nav className="flex items-center gap-7" aria-label="Main">
          <a href="#story" className="nav-link thread-link hidden md:inline">
            The story
          </a>
          <a href="#meaning" className="nav-link thread-link hidden md:inline">
            How it matches
          </a>
          <Link href="/how/" className="nav-link thread-link hidden md:inline">
            Every model call
          </Link>
          <Link href="/demo/" className="nav-cta">
            Try it
          </Link>
        </nav>
      </div>
      {/* the red thread, pulled along as you read */}
      <motion.div className="nav-thread" style={{ scaleX: still ? scrollYProgress : spring }} aria-hidden />
    </header>
  );
}
