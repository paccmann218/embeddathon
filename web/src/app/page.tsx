import { Features } from "@/components/landing/Features";
import { Footer } from "@/components/landing/Footer";
import { GasBook } from "@/components/landing/GasBook";
import { Hero } from "@/components/landing/Hero";
import { MeaningMap } from "@/components/landing/MeaningMap";
import { Nav } from "@/components/landing/Nav";
import { Statement } from "@/components/landing/Statement";
import { WatchScene } from "@/components/landing/WatchScene";

export default function LandingPage() {
  return (
    <main className="relative overflow-clip">
      <Nav />
      <Hero />
      <GasBook />
      <MeaningMap />
      <Features />
      <WatchScene />
      <Statement
        lines={["It remembers.", "It asks her first.", "It never makes things up."]}
        note="Suraksha only shows words that a person wrote or recorded. When nobody has told it something, it says so."
      />
      <Footer />
    </main>
  );
}
