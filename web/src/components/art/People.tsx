import type { ReactNode } from "react";
import { cn } from "@/lib/utils";

/** Suraksha's family, drawn in one hand: flat shapes, warm palette, a slow blink. */

export type Person = "parent" | "rahul" | "priya" | "lakshmi";

const SKIN = { parent: "#c08a63", rahul: "#b47c55", priya: "#c48f68", lakshmi: "#9c6642" } as const;
const BACK = { parent: "#f6dfc6", rahul: "#e9dfcf", priya: "#f3d6cd", lakshmi: "#e3e6cf" } as const;

function Eyes({ y = 26 }: { y?: number }) {
  return (
    <g className="blink" fill="#2f1d17">
      <circle cx="27.6" cy={y} r="1.35" />
      <circle cx="36.4" cy={y} r="1.35" />
    </g>
  );
}

const Smile = ({ y = 31.5 }: { y?: number }) => (
  <path d={`M28.2 ${y}Q32 ${y + 3.2} 35.8 ${y}`} stroke="#6d3b2a" strokeWidth="1.2" strokeLinecap="round" fill="none" />
);

const FACES: Record<Person, ReactNode> = {
  parent: (
    <>
      <circle cx="44.6" cy="15.5" r="6" fill="#b9b1aa" />
      <path d="M7 64C9 47 20 42.5 32 42.5S55 47 57 64Z" fill="#e2a33c" />
      <path d="M33 42.5C46 43.5 55 50 57 64H43C43 54 38 47 29 43Z" fill="var(--alert)" />
      <path d="M43 64C43 54 38 47 29 43" stroke="#f6d48a" strokeWidth="1.3" fill="none" />
      <path d="M28 34h8v9a4 4 0 0 1-8 0Z" fill="#ab7650" />
      <ellipse cx="32" cy="25.5" rx="11" ry="12.5" fill={SKIN.parent} />
      <path d="M20.6 26C17.5 9.5 46.5 9.5 43.4 26 42.5 18 38 16.6 32 14.5 26 16.6 21.5 18 20.6 26Z" fill="#cfc8c1" />
      <path d="M32 11.5v4" stroke="#a89f97" strokeWidth=".8" />
      <Eyes />
      <g stroke="#4a2d22" strokeWidth="1" fill="none">
        <circle cx="27.6" cy="26" r="3.9" />
        <circle cx="36.4" cy="26" r="3.9" />
        <path d="M31.5 25.6h1" />
      </g>
      <circle cx="32" cy="19.8" r="1.3" fill="var(--alert)" />
      <Smile />
    </>
  ),
  rahul: (
    <>
      <path d="M8 64C10 48 21 43.5 32 43.5S54 48 56 64Z" fill="#4d5b45" />
      <path d="M27 43.5 32 51l5-7.5Z" fill="#f4ede2" />
      <path d="M28 34h8v9.5a4 4 0 0 1-8 0Z" fill="#9d6945" />
      <ellipse cx="32" cy="25.5" rx="11" ry="12.5" fill={SKIN.rahul} />
      <path
        d="M21.2 27C22 38.5 27 39.5 32 39.5S42 38.5 42.8 27C42 33 38.5 34 36.6 30.2H27.4C25.5 34 22 33 21.2 27Z"
        fill="#3b2821"
        opacity=".82"
      />
      <path d="M20.6 25C18 9 32 8.5 37 10.5 45 11 45 19 43.4 25 42.4 20 40 17.5 35 17.8 28 18.2 23 17.5 20.6 25Z" fill="#2c1c17" />
      <Eyes y={25.6} />
      <path d="M28.8 32Q32 34.2 35.2 32" stroke="#e9c9b2" strokeWidth="1.2" strokeLinecap="round" fill="none" />
    </>
  ),
  priya: (
    <>
      <path d="M18 24C16 6 48 6 46 24L48.5 49H15.5Z" fill="#33201a" />
      <path d="M8 64C10 48 21 43.5 32 43.5S54 48 56 64Z" fill="#8d3f5b" />
      <path d="M25 44.5Q32 52 39 44.5L36 42.5H28Z" fill={SKIN.priya} />
      <path d="M28 34h8v9a4 4 0 0 1-8 0Z" fill="#ad7753" />
      <ellipse cx="32" cy="25.5" rx="10.6" ry="12.3" fill={SKIN.priya} />
      <path d="M21 27C19 11 33 11 36 13 44 13.5 44.5 21 43 27 41 20 36 19.5 33 15.5 30 20 23 20 21 27Z" fill="#33201a" />
      <Eyes />
      <Smile />
      <circle cx="20.8" cy="31" r="1.2" fill="#e2a33c" />
      <circle cx="43.2" cy="31" r="1.2" fill="#e2a33c" />
    </>
  ),
  lakshmi: (
    <>
      <path d="M42 18C52 22 50 38 47 50L42 49C45 38 45 30 40 24Z" fill="#241611" />
      <g fill="#fffaf0">
        <circle cx="42.5" cy="15" r="2" />
        <circle cx="45.6" cy="17.2" r="2" />
        <circle cx="47.6" cy="20.6" r="2" />
      </g>
      <path d="M8 64C10 48 21 43.5 32 43.5S54 48 56 64Z" fill="#6f7f35" />
      <path d="M31 43.5C20 45 10 50 8 64H22C22 54 27 48 36 44Z" fill="#d9772f" />
      <path d="M28 34h8v9.5a4 4 0 0 1-8 0Z" fill="#885637" />
      <ellipse cx="32" cy="25.5" rx="10.8" ry="12.4" fill={SKIN.lakshmi} />
      <path d="M20.8 25.5C18.5 9.5 45.5 9.5 43.2 25.5 41.5 18.5 37 17 32 13.5 27 17 22.5 18.5 20.8 25.5Z" fill="#241611" />
      <Eyes />
      <circle cx="32" cy="19.8" r="1.2" fill="var(--alert)" />
      <circle cx="35.2" cy="29.3" r=".7" fill="#f2c14e" />
      <Smile />
    </>
  ),
};

export function Portrait({ who, size = 48, ring, className }: { who: Person; size?: number; ring?: boolean; className?: string }) {
  const clip = `face-${who}`;
  return (
    <span
      className={cn("inline-block shrink-0 rounded-full", ring && "portrait-ring", className)}
      style={{ width: size, height: size }}
      aria-hidden
    >
      <svg viewBox="0 0 64 64" width={size} height={size} className="block">
        <clipPath id={clip}>
          <circle cx="32" cy="32" r="32" />
        </clipPath>
        <g clipPath={`url(#${clip})`}>
          <rect width="64" height="64" fill={BACK[who]} />
          {FACES[who]}
        </g>
      </svg>
    </span>
  );
}

/** Sound made visible. `playing` sets the bars moving. */
export function Wave({ bars = 18, playing = true, className }: { bars?: number; playing?: boolean; className?: string }) {
  return (
    <span className={cn("wave", playing && "is-playing", className)} aria-hidden>
      {Array.from({ length: bars }, (_, i) => (
        <i
          key={i}
          style={{ height: `${28 + 72 * Math.abs(Math.sin(i * 1.7) * Math.cos(i * 0.55))}%`, animationDelay: `${(i * 83) % 700}ms` }}
        />
      ))}
    </span>
  );
}
