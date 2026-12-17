"use client";

import type { Api } from "./session";
import type { Reply } from "./types";

// Recorded people only. There is no synthetic voice in this product: if a reply has no clip it is
// simply shown on screen.
let clips: Promise<Record<string, string>> | null = null;
let playing: HTMLAudioElement | null = null;

async function play(src: string): Promise<void> {
  playing?.pause();
  const sound = new Audio(src);
  playing = sound;
  await new Promise<void>((done) => {
    sound.onended = sound.onpause = sound.onerror = () => done();
    sound.play().catch(() => done());
  });
}

export async function playReply(reply: Reply | undefined): Promise<void> {
  if (!reply) return;
  clips ??= fetch("/clips/index.json").then(
    (r) => (r.ok ? r.json() : {}),
    () => ({}),
  );
  const file = (await clips)[`${reply.language}/${reply.key}`];
  if (file) await play(`/clips/${file}`);
}

export async function playVoiceNote(api: Api, id: string): Promise<void> {
  const url = URL.createObjectURL(await api<Blob>(`/voice/${id}`));
  await play(url);
  URL.revokeObjectURL(url);
}

export interface Recording {
  audio_base64: string;
  mime_type: string;
  url: string;
}

export const MAX_SECONDS = 30;

/** Records a voice note. It is stored and played back as spoken, and never transcribed. */
export async function startRecording(): Promise<{ stop: () => Promise<Recording> }> {
  const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  const type = ["audio/webm", "audio/mp4", "audio/ogg"].find((m) => MediaRecorder.isTypeSupported(m));
  const recorder = new MediaRecorder(stream, type ? { mimeType: type, audioBitsPerSecond: 32_000 } : undefined);
  const parts: Blob[] = [];
  recorder.ondataavailable = (event) => parts.push(event.data);
  const done = new Promise<Recording>((resolve, reject) => {
    recorder.onstop = () => {
      stream.getTracks().forEach((track) => track.stop());
      const blob = new Blob(parts, { type: recorder.mimeType });
      const reader = new FileReader();
      reader.onerror = () => reject(new Error("The recording could not be read."));
      reader.onload = () =>
        resolve({
          audio_base64: String(reader.result).split(",", 2)[1] ?? "",
          mime_type: recorder.mimeType,
          url: URL.createObjectURL(blob),
        });
      reader.readAsDataURL(blob);
    };
  });
  recorder.start();
  const timer = window.setTimeout(() => recorder.state === "recording" && recorder.stop(), MAX_SECONDS * 1000);
  return {
    stop: () => {
      window.clearTimeout(timer);
      if (recorder.state === "recording") recorder.stop();
      return done;
    },
  };
}
