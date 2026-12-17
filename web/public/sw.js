/* Wakes Rahul's phone when Amma has a question. Shows the message; the app reads the rest. */
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (event) => event.waitUntil(self.clients.claim()));

self.addEventListener("push", (event) => {
  const data = event.data ? event.data.json() : {};
  event.waitUntil(
    self.registration.showNotification(data.title || "Suraksha", {
      body: data.body || "",
      icon: "/icons/icon-192.png",
      badge: "/icons/icon-192.png",
      tag: data.msg_id,
      requireInteraction: data.type === "emergency",
    }),
  );
});

self.addEventListener("notificationclick", (event) => {
  event.notification.close();
  event.waitUntil(
    self.clients.matchAll({ type: "window", includeUncontrolled: true }).then((open) => {
      const app = open.find((w) => /\/(family|demo)\//.test(w.url));
      return app ? app.focus() : self.clients.openWindow("/family/");
    }),
  );
});
