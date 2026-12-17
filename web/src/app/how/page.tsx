"use client";

import { useEffect, useState } from "react";
import { AppHeader, AppShell, Banner, PillLink, StatTile } from "@/components/ui/Shell";
import { publicApi } from "@/lib/session";
import type { ModelCalls } from "@/lib/types";

export default function How() {
  const [out, setOut] = useState<ModelCalls | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  useEffect(() => {
    const load = () =>
      publicApi<ModelCalls>("/model-calls").then(
        (next) => {
          setOut(next);
          setProblem(null);
        },
        (e: Error) => setProblem(e.message),
      );
    void load();
    const timer = window.setInterval(() => void load(), 4000);
    return () => window.clearInterval(timer);
  }, []);
  return (
    <AppShell>
      <AppHeader label="How it works" actions={<PillLink href="/demo/">Try it</PillLink>} />
      {problem && <Banner tone="alert">{problem}</Banner>}
      <section>
        <h1 className="display m-0 text-[clamp(1.9rem,4.5vw,3rem)]">One model, every call in the open</h1>
        <p className="m-0 mt-4 max-w-[64ch] leading-relaxed text-ink-soft">
          Param 2 Embedding turns a sentence into a list of numbers that stands for its meaning. Suraksha compares those numbers, and plain
          code decides what happens next. The model never writes anything, so it cannot make up a medicine, a place or a promise.
        </p>
      </section>
      {out && (
        <>
          {!out.connected && (
            <Banner tone="warn">Param 2 is not connected on this server, so only texts it has already seen will work.</Banner>
          )}
          <div className="grid gap-3 sm:grid-cols-3">
            <StatTile label="Calls since start" value={String(out.totals.calls)} />
            <StatTile label="Texts sent" value={String(out.totals.texts_sent)} />
            <StatTile label="Answered from cache" value={String(out.totals.texts_cached)} hint="A text already seen is not sent again" />
          </div>
          <section className="panel overflow-x-auto p-5">
            <h2 className="m-0 mb-3 text-[1.15rem]">Every reason it is called</h2>
            <table className="w-full min-w-[640px] border-collapse text-left text-[0.95rem]">
              <thead>
                <tr className="border-b border-line text-ink-soft">
                  <th className="py-2 pr-4 font-semibold">Feature</th>
                  <th className="py-2 pr-4 font-semibold">What is sent</th>
                  <th className="py-2 font-semibold">When</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(out.purposes).map(([id, p]) => (
                  <tr key={id} className="border-b border-line/60 align-top">
                    <td className="py-2.5 pr-4 font-semibold">{p.feature}</td>
                    <td className="py-2.5 pr-4 text-ink-soft">{p.what}</td>
                    <td className="py-2.5 text-ink-soft">{p.when}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </section>
          <section className="panel overflow-x-auto p-5">
            <h2 className="m-0 mb-1 text-[1.15rem]">Latest calls</h2>
            <p className="m-0 mb-3 text-[0.92rem] text-ink-soft">
              Across all visitors. Counts and timings only, never anyone&apos;s words.
            </p>
            <table className="tnum w-full min-w-[560px] border-collapse text-left text-[0.85rem]">
              <tbody>
                {out.recent.slice(0, 15).map((c, i) => (
                  <tr key={i} className="border-b border-line/60">
                    <td className="py-2 pr-4 text-ink-soft">{c.at.slice(11, 19)}</td>
                    <td className="py-2 pr-4">{c.purpose}</td>
                    <td className="py-2 pr-4">
                      {c.sent} sent, {c.texts - c.sent} cached
                    </td>
                    <td className="py-2 pr-4">{c.ms} ms</td>
                    <td className={c.ok ? "py-2 text-ok" : "py-2 text-alert"}>{c.ok ? "ok" : "failed"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </section>
        </>
      )}
    </AppShell>
  );
}
