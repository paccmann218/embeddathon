import type { Metadata, Viewport } from "next";
import { SessionProvider } from "@/lib/session";
import { instrumentSans, jetbrainsMono, notoDevanagari, notoKannada, syne } from "./fonts";
import "./globals.css";
import "./motion.css";

export const metadata: Metadata = {
  title: "Suraksha Yaad: a family memory for an ageing parent",
  description:
    "Amma asks in Hindi, her son answers in English, her helper writes in Kannada. One shared memory, powered only by Param 2 Embedding.",
  manifest: "/manifest.webmanifest",
  icons: { icon: "/icons/icon-192.png", apple: "/icons/icon-192.png" },
};

export const viewport: Viewport = { themeColor: "#f7f3ea", width: "device-width", initialScale: 1, viewportFit: "cover" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  const fonts = [instrumentSans, syne, jetbrainsMono, notoDevanagari, notoKannada].map((f) => f.variable).join(" ");
  return (
    <html lang="en" className={fonts}>
      <body>
        <SessionProvider>{children}</SessionProvider>
      </body>
    </html>
  );
}
