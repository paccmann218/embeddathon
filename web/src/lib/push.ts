"use client";

import type { Api } from "./session";
import { publicApi } from "./session";

function bytes(base64: string): BufferSource {
  const raw = atob((base64 + "=".repeat((4 - (base64.length % 4)) % 4)).replace(/-/g, "+").replace(/_/g, "/"));
  return Uint8Array.from(raw, (c) => c.charCodeAt(0));
}

/** Real browser notifications. Must be called from a tap. Returns what happened, in words. */
export async function enablePush(api: Api): Promise<string> {
  if (!("serviceWorker" in navigator) || !("PushManager" in window)) return "This browser can't show notifications.";
  const { key } = await publicApi<{ key: string }>("/push/key");
  if (!key) return "Notifications aren't set up on this server.";
  if ((await Notification.requestPermission()) !== "granted") return "Notifications are blocked in this browser.";
  await navigator.serviceWorker.register("/sw.js");
  const worker = await navigator.serviceWorker.ready;
  const subscription =
    (await worker.pushManager.getSubscription()) ??
    (await worker.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: bytes(key) }));
  await api("/push/subscribe", { json: subscription.toJSON() });
  return "Notifications are on.";
}
