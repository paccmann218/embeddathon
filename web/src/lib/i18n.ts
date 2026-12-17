import type { Language, Member, State } from "./types";

export const LANGUAGES: { id: Language; label: string }[] = [
  { id: "hi-IN", label: "हिन्दी" },
  { id: "kn-IN", label: "ಕನ್ನಡ" },
  { id: "en-IN", label: "English" },
];
export const LANGUAGE_NAMES: Record<Language, string> = { "hi-IN": "Hindi", "kn-IN": "Kannada", "en-IN": "English" };

// Order: Hindi, Kannada, English. Drafted by AI; see data/replies.json for who checked them.
const S = {
  placeholder: ["पूछिए या बताइए…", "ಕೇಳಿ ಅಥವಾ ಹೇಳಿ…", "Ask or tell me something…"],
  send: ["भेजें", "ಕಳುಹಿಸಿ", "Send"],
  yes: ["हाँ", "ಹೌದು", "Yes"],
  no: ["नहीं", "ಬೇಡ", "No"],
  okay: ["ठीक है", "ಸರಿ", "Okay"],
  askFamily: ["हाँ, पूछिए", "ಹೌದು, ಕೇಳಿ", "Yes, ask"],
  iAsk: ["मैं पूछ रही हूँ", "ನಾನು ಕೇಳುತ್ತಿದ್ದೇನೆ", "I'm asking"],
  rememberIt: ["इसे याद रखो", "ಇದನ್ನು ನೆನಪಿಟ್ಟುಕೋ", "Remember this"],
  took: ["ले ली", "ತೆಗೆದುಕೊಂಡೆ", "Taken"],
  left: ["बाकी है", "ಬಾಕಿ ಇದೆ", "Not yet"],
  noneAsk: ["इनमें से नहीं, पूछिए", "ಇವುಗಳಲ್ಲಿ ಅಲ್ಲ, ಕೇಳಿ", "None of these, please ask"],
  areYouOkay: ["क्या आप ठीक हैं?", "ನೀವು ಚೆನ್ನಾಗಿದ್ದೀರಾ?", "Are you okay?"],
  doctor: ["डॉक्टर के लिए", "ಡಾಕ್ಟರ್‌ಗಾಗಿ", "For the doctor"],
  callHelp: ["मदद बुलाइए", "ಸಹಾಯ ಕರೆಯಿರಿ", "Get help"],
  imOkay: ["मैं ठीक हूँ", "ನಾನು ಚೆನ್ನಾಗಿದ್ದೇನೆ", "I'm okay"],
  cantGetUp: ["उठ नहीं पा रही", "ಏಳಲು ಆಗುತ್ತಿಲ್ಲ", "I can't get up"],
  medicines: ["आज की दवाएँ", "ಇಂದಿನ ಮಾತ್ರೆಗಳು", "Today's medicines"],
  memories: ["मेरी यादें", "ನನ್ನ ನೆನಪುಗಳು", "My memories"],
  privacy: ["मेरे नियम", "ನನ್ನ ನಿಯಮಗಳು", "My rules"],
  talk: ["बातचीत", "ಮಾತುಕತೆ", "Talk"],
  why: ["यह जवाब क्यों?", "ಈ ಉತ್ತರ ಏಕೆ?", "Why this answer?"],
  listen: ["{name} की आवाज़ सुनिए", "{name} ಅವರ ಧ್ವನಿ ಕೇಳಿ", "Hear {name}'s voice"],
  forget: ["भूल जाओ", "ಮರೆತುಬಿಡು", "Forget"],
  onlyMe: ["सिर्फ़ मेरे लिए", "ನನಗೆ ಮಾತ್ರ", "Only me"],
  shared: ["परिवार भी देख सकता है", "ಮನೆಯವರೂ ನೋಡಬಹುದು", "Family can see"],
  thinking: ["सोच रही हूँ…", "ಯೋಚಿಸುತ್ತಿದ್ದೇನೆ…", "Thinking…"],
  you: ["आप", "ನೀವು", "You"],
  pinIt: ["हाँ, सामने लगा दो", "ಹೌದು, ಮುಂದೆ ಇಡಿ", "Yes, keep it here"],
  pinned: ["सामने लगाया हुआ", "ಮುಂದೆ ಇಟ್ಟಿರುವುದು", "Kept in view"],
  answered: ["{name} ने जवाब दिया", "{name} ಉತ್ತರ ಕೊಟ್ಟಿದ್ದಾರೆ", "{name} answered"],
  noHealth: ["परिवार को मेरी तबीयत न बताएँ", "ನನ್ನ ಆರೋಗ್ಯದ ಬಗ್ಗೆ ಮನೆಯವರಿಗೆ ಹೇಳಬೇಡಿ", "Don't share my health with family"],
  exceptEmergency: ["आपात स्थिति में फिर भी बताया जाएगा।", "ತುರ್ತು ಸಂದರ್ಭದಲ್ಲಿ ಮಾತ್ರ ತಿಳಿಸಲಾಗುತ್ತದೆ.", "They are still told in an emergency."],
  fallButton: ["गिरने का अभ्यास", "ಬೀಳುವಿಕೆಯ ಅಭ್ಯಾಸ", "Practise a fall"],
  writeNote: ["आज का हाल लिखिए", "ಇಂದಿನ ವಿಷಯ ಬರೆಯಿರಿ", "Write today's note"],
  findSentence: ["वाक्य खोजिए", "ವಾಕ್ಯ ಹುಡುಕಿ", "Find the sentence"],
  whichOne: ["सही वाक्य चुनिए", "ಸರಿಯಾದ ವಾಕ್ಯ ಆರಿಸಿ", "Tap the one you mean"],
  opposites: [
    "ध्यान से पढ़िए: उलटे मतलब वाले वाक्य साथ हैं।",
    "ಗಮನವಿಟ್ಟು ಓದಿ: ವಿರುದ್ಧ ಅರ್ಥದ ವಾಕ್ಯಗಳು ಜೊತೆಗಿವೆ.",
    "Read carefully: opposites are shown together.",
  ],
  nothingFits: ["कोई वाक्य मेल नहीं खाया।", "ಯಾವ ವಾಕ್ಯವೂ ಹೊಂದಲಿಲ್ಲ.", "No sentence fits."],
  keepMine: ["मेरे ही शब्द रखिए", "ನನ್ನ ಮಾತುಗಳನ್ನೇ ಇಡಿ", "Keep my own words"],
  saved: ["सहेज लिया", "ಉಳಿಸಲಾಗಿದೆ", "Saved"],
  recentNotes: ["हाल की बातें", "ಇತ್ತೀಚಿನ ಟಿಪ್ಪಣಿಗಳು", "Recent notes"],
  connectWatch: ["घड़ी जोड़िए", "ವಾಚ್ ಜೋಡಿಸಿ", "Connect a watch"],
  watchCode: ["घड़ी पर यह कोड डालिए। दस मिनट तक चलेगा।", "ಈ ಕೋಡ್ ಅನ್ನು ವಾಚ್‌ನಲ್ಲಿ ಹಾಕಿ. ಹತ್ತು ನಿಮಿಷ ಕೆಲಸ ಮಾಡುತ್ತದೆ.", "Enter this code on the watch. It works for ten minutes."],
  notTranslated: ["अनुवाद नहीं किया गया", "ಅನುವಾದಿಸಿಲ್ಲ", "shown as written"],
} as const;

const INDEX: Record<Language, 0 | 1 | 2> = { "hi-IN": 0, "kn-IN": 1, "en-IN": 2 };
export type Key = keyof typeof S;

export function t(key: Key, language: Language, name = ""): string {
  return S[key][INDEX[language]].replace("{name}", name);
}

export function nameOf(person: Pick<Member, "name" | "name_hi" | "name_kn"> | State["parent"] | undefined, language: Language): string {
  if (!person) return "";
  return (language === "hi-IN" && person.name_hi) || (language === "kn-IN" && person.name_kn) || person.name;
}
