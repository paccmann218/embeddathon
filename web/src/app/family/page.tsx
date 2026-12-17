"use client";

import { useEffect, useState } from "react";
import { FamilyScreen } from "@/components/FamilyScreen";
import { Single } from "@/components/Single";

export default function Page() {
  const [as, setAs] = useState<"rahul" | "priya">("rahul");
  useEffect(() => {
    if (new URLSearchParams(window.location.search).get("as") === "priya") setAs("priya");
  }, []);
  return (
    <Single label="Family phone">
      <FamilyScreen key={as} as={as} />
    </Single>
  );
}
