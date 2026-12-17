"use client";

import { useEffect, useState } from "react";
import { Words } from "@/components/pieces";
import type { Api } from "@/lib/session";
import type { Language, Sheet } from "@/lib/types";

const TOPICS: Record<string, string> = {
  sleep: "Sleep",
  pain: "Pain",
  food: "Food and water",
  mood: "Mood",
  movement: "Walking and falls",
  health: "How she felt",
  medicine: "Medicine notes",
  other: "Other",
};

export function VisitSheet({ api, language }: { api: Api; language: Language }) {
  const [sheet, setSheet] = useState<Sheet | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  useEffect(() => {
    api<Sheet>("/visit-sheet").then(setSheet, (e: Error) => setProblem(e.message));
  }, [api]);
  if (problem) return <p className="text-alert">{problem}</p>;
  if (!sheet) return <p className="text-ink-soft">…</p>;
  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h3 className="m-0 text-[1.2rem]">For the doctor: last {sheet.days} days</h3>
        <button type="button" className="btn btn-ghost no-print" onClick={() => window.print()}>
          Print
        </button>
      </div>
      <p className="m-0 text-[1.05rem]">
        Doses taken: <strong className="tnum">{sheet.medicines.taken}</strong>. Missed:{" "}
        <strong className="tnum">{sheet.medicines.missed}</strong>. <span className="text-ink-soft">From the medicine log.</span>
      </p>
      {sheet.groups.map((g) => (
        <section key={g.topic} className="panel p-4">
          <h4 className="m-0 mb-3 text-[1rem]">
            {TOPICS[g.topic] ?? g.topic} <span className="tnum text-ink-soft">({g.notes.length})</span>
          </h4>
          <ul className="m-0 flex list-none flex-col gap-3 p-0">
            {g.notes.map((n, i) => (
              <li key={i} className="grid grid-cols-[6.2rem_1fr] gap-3">
                <span className="tnum text-[0.85rem] text-ink-soft">{n.date}</span>
                <div>
                  <Words note={n} reader={language} />
                  <span className="text-[0.85rem] text-ink-soft">{n.said_by_name}</span>
                </div>
              </li>
            ))}
          </ul>
        </section>
      ))}
      <p className="m-0 text-[0.9rem] text-ink-soft">
        These are the family&apos;s own words, grouped by topic. Nothing here is a diagnosis or a summary.
      </p>
    </div>
  );
}
