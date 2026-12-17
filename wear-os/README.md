# Suraksha on the wrist (Wear OS)

A small watch app for Amma, using the same server and the same memory as her tablet.

| Moment | What happens |
|---|---|
| She taps **Talk** | The watch opens its own input screen, where she can dictate, type or draw letters. The app receives only the finished text and sends it to `POST /api/say` |
| Suraksha answers | The words appear one short line at a time. **Read** shows everything again |
| Nobody has told it | She taps **Yes**, and Rahul is asked |
| Rahul answers | The watch buzzes and shows his words. **Hear it** plays the voice note he recorded |
| It feels a fall | The face turns red and asks if she can get up: **I'm okay** or **Get help**. No reply in two minutes brings in family |

**No AI runs here.** The app has no microphone permission, sends no audio, and makes no voice of its own. The watch's
keyboard or dictation belongs to the watch, like the keyboard on a phone. Fall detection (`health/FallDetector.kt`) is
fixed rules on the accelerometer.

## Connect it

1. On Amma's tablet, open **मेरे नियम** (My rules) and tap **घड़ी जोड़िए** (Connect a watch).
2. On the watch, tap the button and enter the six digits.

## Build

Copy `local.properties.example` to `local.properties` and set `suraksha.api` to your server's address, then:

```bash
./gradlew :app:assembleDebug    # app/build/outputs/apk/debug/app-debug.apk
```

## Status

The app builds and passes Android lint without errors. This version has **not yet been tested on a real watch**.
