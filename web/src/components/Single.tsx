"use client";

import type { ReactNode } from "react";
import { AppHeader, AppShell, Banner, PillLink } from "@/components/ui/Shell";
import { useSession } from "@/lib/session";

/** One person's screen on its own, for a real second phone. */
export function Single({ label, children }: { label: string; children: ReactNode }) {
  const { error, visitor } = useSession();
  return (
    <AppShell width="narrow">
      <div className="no-print">
        <AppHeader label={label} actions={<PillLink href="/demo/">See it side by side</PillLink>} />
      </div>
      {error && <Banner tone="alert">{error}</Banner>}
      {visitor ? children : !error && <p className="text-ink-soft">Setting up your private copy…</p>}
    </AppShell>
  );
}
