export type Language = "hi-IN" | "kn-IN" | "en-IN";
export type PersonId = "parent" | "rahul" | "priya" | "lakshmi";
type InLanguages = Record<Language, string>;

export interface Reply {
  key: string;
  language: Language;
  text: string;
}

export interface Memory {
  id: string;
  text: string;
  language: Language;
  in_languages: InLanguages | null;
  said_by: string;
  said_by_names: InLanguages;
  visibility: "hers" | "shared";
  category: string;
  voice_note_id: string | null;
  created_at: string;
  date: string;
  score?: number;
}

export interface Why {
  status: "found" | "unsure" | "unknown";
  score: number | null;
  lead: number | null;
  lead_cutoff: number;
  answer_cutoff: number;
  maybe_cutoff: number;
  calibrated: boolean;
  compared_with: number;
  runner_up: { text: string; score: number } | null;
  replaced: string | null;
}

export interface Medicine {
  id: string;
  names: InLanguages;
  time: string | null;
  taken: boolean;
  taken_at: string | null;
}

export type Offer =
  | { kind: "ask_family"; question_id: string; member_id: string }
  | { kind: "send_message"; member_id: string; text: string }
  | { kind: "ask_or_remember"; text: string }
  | { kind: "pin"; memory_id: string; reply: Reply }
  | { kind: "confirm_medicine" | "call_for_help" | "open_memories" };

export interface TurnResult {
  reply?: Reply;
  memory?: Memory;
  options?: Memory[];
  medicines?: Medicine[];
  offer?: Offer;
  why?: Why;
  question_id?: string;
  maybe_help?: boolean;
  understood?: { intent: string | null; ranking: { intent: string; score: number }[] };
}

export interface Message {
  id: string;
  kind: string;
  title: string;
  body: string;
  data: { question_id?: string; memory_id?: string; voice_note_id?: string | null; reminder_id?: string };
}

export interface Question {
  id: string;
  text: string;
  language: Language;
  asked_at: string;
}

export interface Member {
  id: PersonId;
  name: string;
  name_hi?: string;
  name_kn?: string;
  relation: string;
  role: string;
}

export interface Emergency {
  status: "asking" | "family_told" | "okay" | "closed";
  at: string;
  reason?: string;
}

export interface State {
  who: PersonId;
  parent: { name: string; name_hi: string; name_kn: string };
  members: Member[];
  messages: Message[];
  emergency: Emergency | null;
  medicines?: Medicine[];
  pinned?: Memory[];
  questions?: Question[];
}

export interface CareSentence extends InLanguages {
  id: string;
  topic: string;
  opposite: string | null;
  score: number;
}

export interface Card {
  emergency: Emergency | null;
  lines: { field: "spare_key" | "allergies" | "doctor"; status: "confirmed" | "not_recorded" | "private"; memory?: Memory }[];
  medicines: Medicine[] | null;
  address: string | null;
  number: string;
}

export interface Sheet {
  days: number;
  groups: {
    topic: string;
    notes: { date: string; text: string; language: Language; in_languages: InLanguages | null; said_by_name: string; grouped_by: string }[];
  }[];
  medicines: { taken: number; missed: number; source: string };
}

export interface ModelCalls {
  model: string;
  backend: string;
  connected: boolean;
  totals: { calls: number; texts_sent: number; texts_cached: number };
  purposes: Record<string, { feature: string; what: string; when: string }>;
  recent: { at: string; purpose: string; feature: string; texts: number; sent: number; ms: number; backend: string; ok: boolean }[];
  sentences_checked_by: Record<Language, string | null>;
}
