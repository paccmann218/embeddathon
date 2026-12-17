"use client";

import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import { useEffect, useState } from "react";
import { Portrait, Wave } from "@/components/art/People";

const EASE = [0.22, 1, 0.36, 1] as const;
/** How long each beat of the loop holds: ask, travel, answer, return, rest. */
const BEATS = [2400, 1700, 2600, 1800, 3600];

/**
 * The whole product in one picture. Amma asks from her chair, a red thread carries the question to
 * Rahul, and his answer comes back along it. With reduced motion, the finished picture is shown.
 */
export function LivingRoom() {
  const still = useReducedMotion();
  const [beat, setBeat] = useState(0);

  useEffect(() => {
    if (still) return;
    const timer = window.setTimeout(() => setBeat((b) => (b + 1) % BEATS.length), BEATS[beat]);
    return () => window.clearTimeout(timer);
  }, [beat, still]);

  const at = still ? 4 : beat;
  return (
    <div
      className="living-room"
      role="img"
      aria-label="Amma sits in her armchair with a tablet. She asks in Hindi where the gas book is. A red thread carries the question to her son Rahul, and his answer travels back to her."
    >
      <svg viewBox="0 0 680 620" className="block h-auto w-full" aria-hidden>
        <defs>
          <linearGradient id="dawn" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#f9d9b0" />
            <stop offset=".6" stopColor="#fbe9cf" />
            <stop offset="1" stopColor="#f6dcc0" />
          </linearGradient>
          <linearGradient id="chair" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="#7d3b2e" />
            <stop offset="1" stopColor="#5c281f" />
          </linearGradient>
          <linearGradient id="silk" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="#efb64e" />
            <stop offset="1" stopColor="#d9952c" />
          </linearGradient>
          <radialGradient id="lamp" cx=".5" cy="0" r="1">
            <stop offset="0" stopColor="#ffdf9a" stopOpacity=".75" />
            <stop offset="1" stopColor="#ffdf9a" stopOpacity="0" />
          </radialGradient>
          <clipPath id="arch">
            <path d="M62 404V214c0-34 22-40 30-62 10-28 34-30 52-54 12-16 20-30 26-44 6 14 14 28 26 44 18 24 42 26 52 54 8 22 30 28 30 62v190Z" />
          </clipPath>
        </defs>

        {/* the window: a cusped arch, morning over the city */}
        <g clipPath="url(#arch)">
          <rect x="50" y="40" width="240" height="370" fill="url(#dawn)" />
          <circle className="sun" cx="196" cy="206" r="34" fill="#ee7b3f" />
          <g className="birds" stroke="#6b4032" strokeWidth="2.2" strokeLinecap="round" fill="none">
            <path d="M104 176q6-7 11 0q5-7 11 0" />
            <path d="M134 156q5-6 9 0q4-6 9 0" />
          </g>
          <path d="M50 330h26v-44h22v-26h24v70h16v-52h30v30h18v-62h26v84h20v-46h26v46h40v90H50Z" fill="#dfae86" />
          <path d="M50 360h34v-24h26v24h34v-34h28v34h30v-22h30v22h60v60H50Z" fill="#c98b66" />
          <g fill="#8c4b36" opacity=".55">
            <path d="M84 292h5v6h-5zM104 270h5v6h-5zM104 286h5v6h-5zM150 290h5v6h-5zM160 290h5v6h-5zM206 262h5v6h-5zM206 280h5v6h-5z" />
          </g>
          <g className="palm">
            <path d="M256 404C252 372 254 344 262 312" stroke="#5f3325" strokeWidth="6" fill="none" strokeLinecap="round" />
            <path
              d="M262 312C244 296 228 300 220 314 236 306 250 308 262 312 250 290 258 280 272 276 266 290 264 302 262 312 276 296 292 298 302 312 286 308 272 308 262 312Z"
              fill="#4f5f2c"
            />
          </g>
        </g>
        <path
          d="M62 404V214c0-34 22-40 30-62 10-28 34-30 52-54 12-16 20-30 26-44 6 14 14 28 26 44 18 24 42 26 52 54 8 22 30 28 30 62v190Z"
          fill="none"
          stroke="#5c281f"
          strokeWidth="9"
          strokeLinejoin="round"
        />
        <path d="M170 60v344M62 262h216" stroke="#5c281f" strokeWidth="4" opacity=".85" />
        <rect x="46" y="402" width="248" height="14" rx="4" fill="#5c281f" />

        {/* the lamp */}
        <path d="M486 124 392 372h232Z" fill="url(#lamp)" className="glow" />
        <path d="M508 0v84" stroke="#5c281f" strokeWidth="3" />
        <path d="M466 124c0-26 18-42 42-42s42 16 42 42Z" fill="#c9742f" />
        <path d="M466 124h84" stroke="#f6d48a" strokeWidth="4" strokeLinecap="round" />

        {/* floor and rug */}
        <path d="M16 556h648" stroke="#5c281f" strokeWidth="3" strokeLinecap="round" opacity=".28" />
        <ellipse cx="392" cy="568" rx="222" ry="26" fill="#e6c9a6" />
        <ellipse
          cx="392"
          cy="568"
          rx="196"
          ry="20"
          fill="none"
          stroke="var(--alert)"
          strokeWidth="2.5"
          strokeDasharray="2 9"
          strokeLinecap="round"
        />

        {/* money plant */}
        <g className="sway">
          <path
            d="M112 500C104 470 92 452 70 440M112 500C112 462 118 440 132 420M112 500C124 474 138 464 160 460"
            stroke="#4f5f2c"
            strokeWidth="4"
            fill="none"
            strokeLinecap="round"
          />
          <g fill="#6f7f35">
            <path d="M70 440c-18-2-26 8-28 20 16 4 28-4 28-20Z" />
            <path d="M132 420c-2-18 8-27 21-29 4 16-5 28-21 29Z" />
            <path d="M160 460c14-11 27-8 35 3-12 11-27 10-35-3Z" />
            <path d="M92 462c-4-16 4-26 16-30 6 14 0 27-16 30Z" fill="#879640" />
            <path d="M118 462c14-4 24 3 28 14-13 6-26 1-28-14Z" fill="#879640" />
          </g>
        </g>
        <path d="M80 500h64l-8 52a8 8 0 0 1-8 6H96a8 8 0 0 1-8-6Z" fill="#c9602f" />
        <rect x="74" y="494" width="76" height="13" rx="5" fill="#de7a42" />

        {/* armchair */}
        <path d="M318 556v-22M560 556v-22" stroke="#3f1c15" strokeWidth="12" strokeLinecap="round" />
        <path d="M338 520V328c0-46 34-72 102-72s102 26 102 72v192Z" fill="url(#chair)" />
        <path d="M366 330c0-30 26-46 74-46s74 16 74 46" stroke="#a2594a" strokeWidth="3" fill="none" opacity=".7" />
        <path d="M296 444c0-20 14-32 32-32s32 12 32 32v96h-64ZM520 444c0-20 14-32 32-32s32 12 32 32v96h-64Z" fill="#6b3025" />
        <rect x="326" y="488" width="228" height="52" rx="18" fill="#8a4536" />

        {/* Amma */}
        <g className="breathe">
          <path d="M376 494C350 494 336 506 332 528L324 548h58l10-20h98c16 0 22-14 18-34l-12-34H388Z" fill="url(#silk)" />
          <path d="M324 548h58l3-9h-58Z" fill="var(--alert)" />
          <path d="M318 548h34c8 0 9 11 0 11h-40c-6 0-4-11 6-11Z" fill="#5c281f" />
          <path d="M394 344c4-26 24-34 48-34s46 10 52 38l18 122H380Z" fill="url(#silk)" />
          <path d="M452 310c26 2 38 16 42 38l18 122h-50C458 420 440 352 420 314Z" fill="var(--alert)" />
          <path d="M420 314c20 38 38 106 42 156" stroke="#f9dc98" strokeWidth="4" fill="none" />
          <path d="M428 296h28v22a14 14 0 0 1-28 0Z" fill="#ab7650" />
          <g className="nod">
            <circle cx="482" cy="222" r="21" fill="#b9b1aa" />
            <ellipse cx="440" cy="254" rx="38" ry="43" fill="#c08a63" />
            <path d="M400 258c-12-58 92-60 80 0-3-28-18-34-40-44-22 10-37 16-40 44Z" fill="#cfc8c1" />
            <path d="M440 200v14" stroke="#a89f97" strokeWidth="2" />
            <circle cx="478" cy="270" r="4" fill="#f2c14e" />
            <g className="blink" fill="#2f1d17">
              <circle cx="423" cy="258" r="4" />
              <circle cx="451" cy="258" r="4" />
            </g>
            <g stroke="#4a2d22" strokeWidth="3" fill="none">
              <circle cx="423" cy="257" r="12.5" />
              <circle cx="451" cy="257" r="12.5" />
              <path d="M435.5 256h3M463 254l14-3" />
            </g>
            <circle cx="437" cy="234" r="4.2" fill="var(--alert)" />
            <path d="M425 278q12 10 25 0" stroke="#6d3b2a" strokeWidth="3.4" fill="none" strokeLinecap="round" />
          </g>
          {/* arms and the tablet */}
          <path d="M398 360c-14 24-22 48-18 78" stroke="url(#silk)" strokeWidth="30" strokeLinecap="round" fill="none" />
          <path d="M381 434c2 14 8 20 20 24" stroke="#c08a63" strokeWidth="18" strokeLinecap="round" fill="none" />
          <g transform="rotate(-9 372 448)">
            <rect x="318" y="412" width="102" height="72" rx="9" fill="#2f1d17" />
            <rect x="325" y="419" width="88" height="58" rx="5" fill="#fdf6ea" />
            <g className="tablet-wave" stroke="var(--alert)" strokeWidth="4" strokeLinecap="round">
              <path d="M341 442v12" />
              <path d="M353 434v28" />
              <path d="M365 440v16" />
              <path d="M377 430v36" />
              <path d="M389 440v16" />
              <path d="M401 443v10" />
            </g>
          </g>
          <path d="M406 452c8 4 14 4 20 0" stroke="#c08a63" strokeWidth="13" strokeLinecap="round" fill="none" />
          <path d="M494 372c10 30 4 60-40 82" stroke="var(--alert)" strokeWidth="28" strokeLinecap="round" fill="none" />
          <path d="M456 452c-10 5-20 7-28 6" stroke="#c08a63" strokeWidth="17" strokeLinecap="round" fill="none" />
          <path d="M452 446l7 14" stroke="#f2c14e" strokeWidth="4" strokeLinecap="round" />
        </g>

        {/* side table, chai, and a sleeping cat */}
        <path d="M630 458v96M606 556h48" stroke="#5c281f" strokeWidth="7" strokeLinecap="round" />
        <rect x="590" y="448" width="80" height="12" rx="6" fill="#7d3b2e" />
        <path d="M612 420h30l-4 28h-22Z" fill="#fdf6ea" stroke="#d9b98e" strokeWidth="2" />
        <path d="M614 430h26l-2 16h-22Z" fill="#b9733f" />
        <g className="steam" stroke="#cda784" strokeWidth="3" fill="none" strokeLinecap="round">
          <path d="M621 410c-5-8 5-12 0-21" />
          <path d="M633 410c-5-8 5-12 0-21" />
        </g>
        <g className="cat">
          <path d="M194 566c0-22 20-34 46-34s44 12 44 30c0 6-6 8-12 8h-66c-8 0-12 0-12-4Z" fill="#d98a4b" />
          <path d="M214 536l3 10M230 532l2 11M246 532l1 11" stroke="#b76a31" strokeWidth="4" strokeLinecap="round" />
          <path d="M196 552c-8-12 2-26 18-25l4-9 8 9c9 3 13 12 10 22-4 12-30 16-40 3Z" fill="#e39a5c" />
          <path d="M203 520l6 8-9 3Z" fill="#e39a5c" />
          <path d="M204 544q4 3 8 0M218 544q4 3 8 0" stroke="#5c281f" strokeWidth="2" fill="none" strokeLinecap="round" />
          <path className="cat-tail" d="M280 562c18 2 24-10 14-20" stroke="#d98a4b" strokeWidth="10" strokeLinecap="round" fill="none" />
        </g>

        {/* the thread */}
        <motion.path
          d="M352 420C300 372 292 318 330 268c34-44 24-96-12-104s-44 44 2 48c70 6 96-74 190-96"
          fill="none"
          stroke="var(--alert)"
          strokeWidth="4"
          strokeLinecap="round"
          initial={false}
          animate={{ pathLength: at === 0 ? 0 : 1, opacity: at === 0 ? 0 : 1 }}
          transition={{ duration: at === 0 ? 0.3 : 1.5, ease: EASE }}
        />
        {!still && (at === 1 || at === 3) && (
          <circle key={at} r="8" fill="var(--alert)" className="bead">
            <animateMotion
              dur="1.5s"
              fill="freeze"
              calcMode="spline"
              keyTimes="0;1"
              keySplines=".22 1 .36 1"
              keyPoints={at === 1 ? "0;1" : "1;0"}
              path="M352 420C300 372 292 318 330 268c34-44 24-96-12-104s-44 44 2 48c70 6 96-74 190-96"
            />
          </circle>
        )}
      </svg>

      <AnimatePresence>
        <motion.div
          key="ask"
          className="room-card room-ask"
          initial={still ? false : { opacity: 0, scale: 0.86, y: 14 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.7, ease: EASE }}
        >
          <p lang="hi">गैस की किताब कहाँ है?</p>
          <span>Where is the gas book?</span>
        </motion.div>
        {at >= 2 && (
          <motion.div
            key="reply"
            className="room-card room-reply"
            initial={still ? false : { opacity: 0, scale: 0.86, x: 16 }}
            animate={{ opacity: 1, scale: 1, x: 0 }}
            exit={{ opacity: 0, scale: 0.94 }}
            transition={{ duration: 0.6, ease: EASE }}
          >
            <Portrait who="rahul" size={46} ring />
            <div>
              <p>Second drawer, under the bills.</p>
              <Wave bars={20} playing={at >= 3 && !still} />
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
