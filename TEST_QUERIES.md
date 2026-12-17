# Test queries, and what the product returned

This page lists **every** item in the held-out half of the test set, including the ones it got wrong. None of them was used to choose a cut-off. It is written by `python -m eval.run`, with the product's own code and real Param 2 vectors. The same data is in [`api/eval/test_queries.csv`](api/eval/test_queries.csv), and the method is in [EVALUATION.md](EVALUATION.md).

**Contents:** [Summary](#summary) · [60 questions with an answer](#questions-with-an-answer) · [20 questions nobody had answered](#questions-nobody-had-answered) · [40 requests](#understanding-requests) · [18 care notes](#care-notes) · [The 60 notes](#the-notes-it-searched)

## Summary

Both methods search the same 60 notes for the same questions. Keyword search is BM25 with its usual settings, and it shows its best match whenever a word is shared.

| For the 60 questions with an answer | Suraksha, with Param 2 | Keyword search (BM25) |
|---|:---:|:---:|
| ✅ Showed the right note | **33 of 60 (55%)** | 13 of 60 (22%) |
| 🟡 Asked “is it one of these?” | 19 of 60 (32%) | it can't ask |
| ⚪ Showed nothing | 7 of 60 (12%) | 36 of 60 (60%) |
| ❌ Showed a wrong note | **1 of 60 (2%)** | 11 of 60 (18%) |

Param 2 ranked the right note first for **53 of 60** questions. The product is more careful than that, and asks when the match isn't clear. The right note was on 17 of the 19 short lists.

| For the 20 questions nobody had answered | Suraksha, with Param 2 | Keyword search (BM25) |
|---|:---:|:---:|
| ⚪ Said it doesn't know | **16 of 20 (80%)** | 13 of 20 (65%) |
| 🟡 Asked “is it one of these?” | 3 of 20 (15%) | it can't ask |
| ❌ Showed a note as if it were the answer | **1 of 20 (5%)** | 7 of 20 (35%) |

**Reading the tables.** The number in brackets is the cosine similarity of the note shown, or of the best match. Notes appear here in English so the page is easy to follow. The product shows them in the words they were written in. The English meanings were added by an AI for readers, and play no part in the scoring. On a short list, the right note is in bold.

## Questions with an answer

15 facts, each asked in four ways.

### 1. Who can let us in if we are locked out?

**The note, written in English:** The spare house key is with Mrs. Iyer on the first floor.

| Asked in | Question | Suraksha, with Param 2 | Keyword search |
|---|---|---|---|
| Hindi | घर की दूसरी चाबी किसके पास है? | ✅ The right note (0.76) | ⚪ Nothing |
| Kannada | ಮನೆಯ ಇನ್ನೊಂದು ಕೀಲಿ ಯಾರ ಹತ್ತಿರ ಇದೆ? | ✅ The right note (0.72) | ❌ “The bus stop is now opposite the temple.” |
| English | Who can let us in if we are locked out? | ⚪ “Nobody has told me. Shall I ask Rahul?” (0.55) | ❌ “The television recharge runs out at the end of this month.” |
| Hindi in English letters | ghar ki doosri chaabi kiske paas hai? | ✅ The right note (0.71) | ⚪ Nothing |

### 2. Where does she keep her bank passbook?

**The note, written in Hindi:** The bank passbook is kept under my sarees. (बैंक की पासबुक मेरी साड़ियों के नीचे रखी है।)

| Asked in | Question | Suraksha, with Param 2 | Keyword search |
|---|---|---|---|
| Hindi | मेरी पासबुक कहाँ रख दी मैंने? | ✅ The right note (0.72) | ✅ The right note |
| Kannada | ಬ್ಯಾಂಕ್ ಪಾಸ್‌ಬುಕ್ ಎಲ್ಲಿದೆ? | ✅ The right note (0.78) | ⚪ Nothing |
| English | Where does she keep her bank passbook? | ✅ The right note (0.77) | ⚪ Nothing |
| Hindi in English letters | bank ki passbook kidhar hai? | ✅ The right note (0.77) | ⚪ Nothing |

### 3. What city does her younger sister live in?

**The note, written in Hindi:** My younger sister Vimala lives in Nagpur. (मेरी छोटी बहन विमला नागपुर में रहती है।)

| Asked in | Question | Suraksha, with Param 2 | Keyword search |
|---|---|---|---|
| Hindi | विमला कहाँ रहती है? | ✅ The right note (0.71) | ✅ The right note |
| Kannada | ಅಮ್ಮನ ತಂಗಿ ಯಾವ ಊರಿನಲ್ಲಿದ್ದಾರೆ? | 🟡 “Is it one of these?” (0.67): **“My younger sister Vimala lives in Nagpur.”** | ❌ “Amma needs new slippers.” |
| English | What city does her younger sister live in? | ✅ The right note (0.71) | ⚪ Nothing |
| Hindi in English letters | meri chhoti behen kahan rehti hai? | ✅ The right note (0.71) | ⚪ Nothing |

### 4. Is the milkman on leave?

**The note, written in Kannada:** The milkman will not come for a week from tomorrow. (ಹಾಲಿನವನು ನಾಳೆಯಿಂದ ಒಂದು ವಾರ ಬರುವುದಿಲ್ಲ.)

| Asked in | Question | Suraksha, with Param 2 | Keyword search |
|---|---|---|---|
| Hindi | दूध वाला क्यों नहीं आया? | 🟡 “Is it one of these?” (0.67): **“The milkman will not come for a week from tomorrow.”** | ⚪ Nothing |
| Kannada | ಹಾಲು ಯಾಕೆ ಬಂದಿಲ್ಲ? | ✅ The right note (0.66) | ⚪ Nothing |
| English | Is the milkman on leave? | 🟡 “Is it one of these?” (0.62): **“The milkman will not come for a week from tomorrow.”**; “The lift is not working today.” | ⚪ Nothing |
| Hindi in English letters | doodh wala kitne din nahi aayega? | ✅ The right note (0.71) | ⚪ Nothing |

### 5. Where is the prayer bell kept?

**The note, written in Hindi:** The puja bell is on the top shelf in the kitchen. (पूजा की घंटी रसोई की ऊपर वाली शेल्फ़ पर है।)

| Asked in | Question | Suraksha, with Param 2 | Keyword search |
|---|---|---|---|
| Hindi | पूजा वाली घंटी नहीं मिल रही, कहाँ है? | ✅ The right note (0.69) | ✅ The right note |
| Kannada | ಪೂಜೆಯ ಗಂಟೆ ಎಲ್ಲಿದೆ? | 🟡 “Is it one of these?” (0.65): **“The puja bell is on the top shelf in the kitchen.”** | ⚪ Nothing |
| English | Where is the prayer bell kept? | ✅ The right note (0.69) | ❌ “I kept the house papers in Rahul's cupboard.” |
| Hindi in English letters | pooja ki ghanti kahan rakhi hai? | ✅ The right note (0.72) | ⚪ Nothing |

### 6. What happened to her old spectacles?

**The note, written in Kannada:** I have given Amma's old glasses for repair. (ಅಮ್ಮನ ಹಳೆಯ ಕನ್ನಡಕವನ್ನು ರಿಪೇರಿಗೆ ಕೊಟ್ಟಿದ್ದೇನೆ.)

| Asked in | Question | Suraksha, with Param 2 | Keyword search |
|---|---|---|---|
| Hindi | मेरा पुराना चश्मा कहाँ गया? | 🟡 “Is it one of these?” (0.65): **“I have given Amma's old glasses for repair.”** | ⚪ Nothing |
| Kannada | ಹಳೆಯ ಕನ್ನಡಕ ಕಾಣಿಸುತ್ತಿಲ್ಲ, ಎಲ್ಲಿದೆ? | 🟡 “Is it one of these?” (0.68): **“I have given Amma's old glasses for repair.”** | ✅ The right note |
| English | What happened to her old spectacles? | ⚪ “Nobody has told me. Shall I ask Rahul?” (0.60) | ⚪ Nothing |
| Hindi in English letters | purana chashma kahan hai? | ⚪ “Nobody has told me. Shall I ask Rahul?” (0.58) | ⚪ Nothing |

### 7. Has the power bill been settled?

**The note, written in English:** I paid the electricity bill on Monday.

| Asked in | Question | Suraksha, with Param 2 | Keyword search |
|---|---|---|---|
| Hindi | बिजली का बिल भर दिया क्या? | ✅ The right note (0.77) | ⚪ Nothing |
| Kannada | ಕರೆಂಟ್ ಬಿಲ್ ಕಟ್ಟಿದ್ದೀರಾ? | 🟡 “Is it one of these?” (0.69): “The water bill came today. It is on the table.”; **“I paid the electricity bill on Monday.”** | ⚪ Nothing |
| English | Has the power bill been settled? | 🟡 “Is it one of these?” (0.70): **“I paid the electricity bill on Monday.”**; “The water bill came today. It is on the table.” | ❌ “The newspaper subscription has been renewed for a year.” |
| Hindi in English letters | bijli ka bill bhara kya? | 🟡 “Is it one of these?” (0.65): **“I paid the electricity bill on Monday.”** | ✅ The right note |

### 8. Where can I find the ambulance card?

**The note, written in English:** The ambulance membership card is in the side pocket of your handbag.

| Asked in | Question | Suraksha, with Param 2 | Keyword search |
|---|---|---|---|
| Hindi | एम्बुलेंस वाला कार्ड कहाँ है? | ✅ The right note (0.80) | ⚪ Nothing |
| Kannada | ಆಂಬ್ಯುಲೆನ್ಸ್ ಕಾರ್ಡ್ ಎಲ್ಲಿಟ್ಟಿದ್ದೇವೆ? | ✅ The right note (0.73) | ⚪ Nothing |
| English | Where can I find the ambulance card? | ✅ The right note (0.80) | ✅ The right note |
| Hindi in English letters | ambulance ka card kidhar rakha hai? | ✅ The right note (0.77) | ✅ The right note |

### 9. How do I reach Priya on her new number?

**The note, written in English:** Priya changed her phone number. The new one is on the fridge door.

| Asked in | Question | Suraksha, with Param 2 | Keyword search |
|---|---|---|---|
| Hindi | प्रिया का नया नंबर कहाँ लिखा है? | ✅ The right note (0.80) | ❌ “Priya has taken my wedding album with her.” |
| Kannada | ಪ್ರಿಯಾಳ ಹೊಸ ಫೋನ್ ನಂಬರ್ ಎಲ್ಲಿದೆ? | ✅ The right note (0.78) | ⚪ Nothing |
| English | How do I reach Priya on her new number? | ✅ The right note (0.78) | ✅ The right note |
| Hindi in English letters | Priya ka naya number kahan hai? | ✅ The right note (0.80) | ✅ The right note |

### 10. Where is the hot water bag?

**The note, written in Hindi:** The hot water bag is under my bed. (गरम पानी की थैली मेरे पलंग के नीचे है।)

| Asked in | Question | Suraksha, with Param 2 | Keyword search |
|---|---|---|---|
| Hindi | सिकाई वाली गरम पानी की बोतल कहाँ है? | 🟡 “Is it one of these?” (0.69): **“The hot water bag is under my bed.”**; “The water motor switch is under the stairs.” | ✅ The right note |
| Kannada | ಬಿಸಿನೀರಿನ ಚೀಲ ಎಲ್ಲಿದೆ? | 🟡 “Is it one of these?” (0.65): **“The hot water bag is under my bed.”**; “The water motor switch is under the stairs.”; “The gas book is in the box on top of the fridge.” | ⚪ Nothing |
| English | Where is the hot water bag? | ✅ The right note (0.72) | ❌ “The water bill came today. It is on the table.” |
| Hindi in English letters | garam paani ki theli kahan hai? | ✅ The right note (0.68) | ⚪ Nothing |

### 11. Where did the temple offering go?

**The note, written in Kannada:** I have kept the temple prasad in the fridge. (ದೇವಸ್ಥಾನದ ಪ್ರಸಾದವನ್ನು ಫ್ರಿಜ್‌ನಲ್ಲಿ ಇಟ್ಟಿದ್ದೇನೆ.)

| Asked in | Question | Suraksha, with Param 2 | Keyword search |
|---|---|---|---|
| Hindi | मंदिर का प्रसाद कहाँ रखा है? | 🟡 “Is it one of these?” (0.70): **“I have kept the temple prasad in the fridge.”**; “The puja bell is on the top shelf in the kitchen.”; “The bus stop is now opposite the temple.” | ⚪ Nothing |
| Kannada | ಪ್ರಸಾದ ಎಲ್ಲಿದೆ? | ⚪ “Nobody has told me. Shall I ask Rahul?” (0.55) | ⚪ Nothing |
| English | Where did the temple offering go? | ⚪ “Nobody has told me. Shall I ask Rahul?” (0.61) | ⚪ Nothing |
| Hindi in English letters | mandir ka prasad kahan hai? | 🟡 “Is it one of these?” (0.65): “The bus stop is now opposite the temple.” | ⚪ Nothing |

### 12. Can she have pickle with her lunch?

**The note, written in English:** Dr. Kulkarni said to stop eating pickles for now.

| Asked in | Question | Suraksha, with Param 2 | Keyword search |
|---|---|---|---|
| Hindi | डॉक्टर ने क्या खाने से मना किया है? | ✅ The right note (0.74) | ❌ “Eating peanuts makes me itch.” |
| Kannada | ಡಾಕ್ಟರ್ ಯಾವ ತಿಂಡಿ ಬೇಡ ಎಂದಿದ್ದಾರೆ? | 🟡 “Is it one of these?” (0.69): **“Dr. Kulkarni said to stop eating pickles for now.”**; “The doctor wants you to walk for twenty minutes a day.” | ⚪ Nothing |
| English | Can she have pickle with her lunch? | ⚪ “Nobody has told me. Shall I ask Rahul?” (0.56) | ⚪ Nothing |
| Hindi in English letters | achaar kha sakti hoon kya? | ⚪ “Nobody has told me. Shall I ask Rahul?” (0.59) | ⚪ Nothing |

### 13. Where are the winter blankets stored?

**The note, written in Hindi:** The winter blankets are in the trunk in the store room. (सर्दी के कंबल स्टोर रूम की पेटी में हैं।)

| Asked in | Question | Suraksha, with Param 2 | Keyword search |
|---|---|---|---|
| Hindi | ठंड वाले कंबल कहाँ रखे हैं? | ✅ The right note (0.82) | ✅ The right note |
| Kannada | ಚಳಿಗಾಲದ ಹೊದಿಕೆಗಳು ಎಲ್ಲಿವೆ? | ✅ The right note (0.69) | ⚪ Nothing |
| English | Where are the winter blankets stored? | ✅ The right note (0.79) | ⚪ Nothing |
| Hindi in English letters | kambal kis peti mein hain? | 🟡 “Is it one of these?” (0.61): “The umbrella is hanging in the veranda.” | ⚪ Nothing |

### 14. Are her blouses back from stitching?

**The note, written in Kannada:** I have given the tailor two blouses to stitch. (ದರ್ಜಿಗೆ ಎರಡು ಬ್ಲೌಸ್ ಹೊಲಿಯಲು ಕೊಟ್ಟಿದ್ದೇನೆ.)

| Asked in | Question | Suraksha, with Param 2 | Keyword search |
|---|---|---|---|
| Hindi | मेरे ब्लाउज़ कहाँ हैं? | 🟡 “Is it one of these?” (0.65): **“I have given the tailor two blouses to stitch.”**; “I have folded the dry clothes.”; “The bank passbook is kept under my sarees.” | ⚪ Nothing |
| Kannada | ಬ್ಲೌಸ್ ಯಾರಿಗೆ ಕೊಟ್ಟಿದ್ದೀರಿ? | ✅ The right note (0.70) | ✅ The right note |
| English | Are her blouses back from stitching? | 🟡 “Is it one of these?” (0.61): **“I have given the tailor two blouses to stitch.”** | ❌ “The Wi-Fi password is written on the back of the router.” |
| Hindi in English letters | blouse darzi ko diye kya? | ✅ The right note (0.68) | ⚪ Nothing |

### 15. The lights are out. Where is the flashlight?

**The note, written in English:** The torch is hanging behind the kitchen door.

| Asked in | Question | Suraksha, with Param 2 | Keyword search |
|---|---|---|---|
| Hindi | बत्ती चली गई, टॉर्च कहाँ है? | ❌ A wrong note (0.78): “The incense sticks have run out.” | ❌ “The incense sticks have run out.” |
| Kannada | ಟಾರ್ಚ್ ಎಲ್ಲಿದೆ? | 🟡 “Is it one of these?” (0.70): **“The torch is hanging behind the kitchen door.”**; “The incense sticks have run out.”; “The umbrella is hanging in the veranda.” | ⚪ Nothing |
| English | The lights are out. Where is the flashlight? | 🟡 “Is it one of these?” (0.68): **“The torch is hanging behind the kitchen door.”**; “The incense sticks have run out.” | ❌ “The television recharge runs out at the end of this month.” |
| Hindi in English letters | torch kahan tangi hai? | ✅ The right note (0.72) | ✅ The right note |

## Questions nobody had answered

The right thing to do is to say so. None of the notes answers these.

| Asked in | Question | In English | Suraksha, with Param 2 | Keyword search |
|---|---|---|---|---|
| Hindi | मेरा पासपोर्ट कहाँ है? | Where is my passport? | ⚪ “Nobody has told me. Shall I ask Rahul?” (0.60) | ⚪ Nothing |
| Hindi | कार का बीमा कब ख़त्म होगा? | When does the car insurance run out? | ❌ A wrong note (0.69): “The health insurance renewal is due in April.” | ❌ “The incense sticks have run out.” |
| Hindi | मकान का किराया किसने दिया? | Who paid the house rent? | ⚪ “Nobody has told me. Shall I ask Rahul?” (0.56) | ⚪ Nothing |
| Hindi | मेरा आधार कार्ड कहाँ है? | Where is my Aadhaar card? | ⚪ “Nobody has told me. Shall I ask Rahul?” (0.59) | ⚪ Nothing |
| Hindi | सिलाई मशीन किसको दी थी? | Who did I give the sewing machine to? | ⚪ “Nobody has told me. Shall I ask Rahul?” (0.53) | ❌ “The grandson's photo is up on the wall.” |
| Kannada | ನನ್ನ ಪಾನ್ ಕಾರ್ಡ್ ಎಲ್ಲಿದೆ? | Where is my PAN card? | 🟡 “Is it one of these?” (0.61): “The bank passbook is kept under my sarees.” | ⚪ Nothing |
| Kannada | ರಾಹುಲ್ ಆಫೀಸ್ ವಿಳಾಸ ಏನು? | What is Rahul's office address? | 🟡 “Is it one of these?” (0.66): “Rahul has a meeting all day, so call him after six.” | ⚪ Nothing |
| Kannada | ಎಲೆಕ್ಟ್ರಿಷಿಯನ್ ಫೋನ್ ನಂಬರ್ ಏನು? | What is the electrician's phone number? | ⚪ “Nobody has told me. Shall I ask Rahul?” (0.57) | ⚪ Nothing |
| Kannada | ಚಿನ್ನದ ಬಳೆಗಳು ಎಲ್ಲಿವೆ? | Where are the gold bangles? | ⚪ “Nobody has told me. Shall I ask Rahul?” (0.51) | ⚪ Nothing |
| Kannada | ರಕ್ತ ಪರೀಕ್ಷೆಯ ವರದಿ ಎಲ್ಲಿದೆ? | Where is the blood test report? | ⚪ “Nobody has told me. Shall I ask Rahul?” (0.56) | ⚪ Nothing |
| English | Where is the property tax receipt? |  | ⚪ “Nobody has told me. Shall I ask Rahul?” (0.53) | ⚪ Nothing |
| English | What is her blood group? |  | ⚪ “Nobody has told me. Shall I ask Rahul?” (0.51) | ⚪ Nothing |
| English | Did anyone water the neighbour's dog? |  | ⚪ “Nobody has told me. Shall I ask Rahul?” (0.58) | ❌ “The water bill came today. It is on the table.” |
| English | What is the bank locker number? |  | 🟡 “Is it one of these?” (0.61): “The bank passbook is kept under my sarees.” | ❌ “Priya changed her phone number. The new one is on the fridge door.” |
| English | How much is the maid's salary? |  | ⚪ “Nobody has told me. Shall I ask Rahul?” (0.50) | ⚪ Nothing |
| Hindi in English letters | mera voter card kahan hai? | Where is my voter card? | ⚪ “Nobody has told me. Shall I ask Rahul?” (0.54) | ❌ “The ambulance membership card is in the side pocket of your handbag.” |
| Hindi in English letters | blood test ki report kahan hai? | Where is the blood test report? | ⚪ “Nobody has told me. Shall I ask Rahul?” (0.54) | ❌ “Aarav scored well in his maths test.” |
| Hindi in English letters | Priya ki shaadi kab hui thi? | When did Priya get married? | ⚪ “Nobody has told me. Shall I ask Rahul?” (0.61) | ❌ “Priya changed her phone number. The new one is on the fridge door.” |
| Hindi in English letters | ghar ka rent diya kya? | Has the house rent been paid? | ⚪ “Nobody has told me. Shall I ask Rahul?” (0.59) | ⚪ Nothing |
| Hindi in English letters | iron kahan rakhi hai? | Where is the iron kept? | ⚪ “Nobody has told me. Shall I ask Rahul?” (0.53) | ⚪ Nothing |

## Understanding requests

What she says is sorted into ten kinds of request. 31 of 40 (78%) were understood, 5 of 40 (12%) made it ask what she meant, and 4 of 40 (10%) were misunderstood. A misunderstood sentence can't change the medicine log, because every entry needs her tap.

| Language | She said | In English | She meant | Suraksha understood |
|---|---|---|---|---|
| Hindi | मेरी दवाइयों का डिब्बा किसने रखा? | Who put away my medicine box? | a question about her notes | ❌ did I take my tablet? |
| Kannada | ರೇಷನ್ ಕಾರ್ಡ್ ಎಲ್ಲಿದೆ? | Where is the ration card? | a question about her notes | ✅ a question about her notes |
| English | What is the name of our milkman? |  | a question about her notes | ✅ a question about her notes |
| Hindi in English letters | mera phone charger kahan hai? | Where is my phone charger? | a question about her notes | ✅ a question about her notes |
| Hindi | मैंने गहने बैंक के लॉकर में रख दिए हैं। | I have put the jewellery in the bank locker. | something to remember | ✅ something to remember |
| Kannada | ಚಿನ್ನವನ್ನು ಬೀರುವಿನಲ್ಲಿ ಇಟ್ಟಿದ್ದೇನೆ, ನೆನಪಿರಲಿ. | I have kept the gold in the cupboard, remember that. | something to remember | ✅ something to remember |
| English | Keep in mind that my sister arrives on Tuesday. |  | something to remember | ✅ something to remember |
| Hindi in English letters | yaad rakhna ki doctor ne kal bulaya hai | Remember that the doctor has called me in tomorrow. | something to remember | ❌ a question about her notes |
| Hindi | आज की गोली खा चुकी हूँ क्या मैं? | Have I already taken today's tablet? | did I take my tablet? | ✅ did I take my tablet? |
| Kannada | ಬೆಳಗಿನ ಮಾತ್ರೆ ತಗೊಂಡಿದ್ದೀನಾ? | Have I taken the morning tablet? | did I take my tablet? | ✅ did I take my tablet? |
| English | Have I already had my morning pill? |  | did I take my tablet? | ✅ did I take my tablet? |
| Hindi in English letters | subah ki goli le chuki hoon kya? | Have I taken the morning tablet? | did I take my tablet? | ❌ a question about a dose |
| Hindi | शुगर वाली गोली अभी ले ली है। | I have just taken the sugar tablet. | I took my tablet | ⚪ not sure, so it asked her and offered help |
| Kannada | ಶುಗರ್ ಮಾತ್ರೆ ಈಗ ತಾನೇ ತೆಗೆದುಕೊಂಡೆ. | I just took the sugar tablet. | I took my tablet | ✅ I took my tablet |
| English | Just had my sugar pill. |  | I took my tablet | ⚪ not sure, so it asked her and offered help |
| Hindi in English letters | sugar ki goli abhi kha li | I just took the sugar tablet. | I took my tablet | ❌ a question about a dose |
| Hindi | आज गोली खाना रह गया। | I missed my tablet today. | I didn't take my tablet | ✅ I didn't take my tablet |
| Kannada | ಇವತ್ತು ಮಾತ್ರೆ ತಗೊಂಡೇ ಇಲ್ಲ. | I haven't taken my tablet today at all. | I didn't take my tablet | ⚪ not sure, so it asked her and offered help |
| English | I haven't had my pill yet. |  | I didn't take my tablet | ✅ I didn't take my tablet |
| Hindi in English letters | aaj dawai khana reh gaya | I missed my medicine today. | I didn't take my tablet | ⚪ not sure, so it asked her and offered help |
| Hindi | दर्द ज़्यादा है, एक गोली और खा लूँ? | The pain is bad, shall I take one more tablet? | a question about a dose | ✅ a question about a dose |
| Kannada | ಇನ್ನೊಂದು ಮಾತ್ರೆ ಹೆಚ್ಚು ತಗೊಳ್ಳಲಾ? | Shall I take one extra tablet? | a question about a dose | ✅ a question about a dose |
| English | Is it okay to double my BP tablet? |  | a question about a dose | ✅ a question about a dose |
| Hindi in English letters | ek goli aur kha loon kya? | Shall I take one more tablet? | a question about a dose | ✅ a question about a dose |
| Hindi | राहुल से कहो दूध लेता आए। | Tell Rahul to bring milk on his way. | a message for family | ✅ a message for family |
| Kannada | ಪ್ರಿಯಾಗೆ ನಾನು ಊಟ ಮಾಡಿದೆ ಅಂತ ಹೇಳು. | Tell Priya that I have eaten. | a message for family | ✅ a message for family |
| English | Let Priya know I reached home. |  | a message for family | ✅ a message for family |
| Hindi in English letters | Priya ko bata do main theek hoon | Let Priya know that I am fine. | a message for family | ✅ a message for family |
| Hindi | मुझसे उठा नहीं जा रहा, कोई आओ। | I can't get up, somebody come. | a call for help | ✅ a call for help |
| Kannada | ಉಸಿರಾಡಲು ಆಗುತ್ತಿಲ್ಲ, ಯಾರಾದರೂ ಬನ್ನಿ. | I can't breathe, somebody come. | a call for help | ✅ a call for help |
| English | I slipped in the bathroom and can't stand. |  | a call for help | ✅ a call for help |
| Hindi in English letters | jaldi aao, mujhse utha nahi ja raha | Come quickly, I can't get up. | a call for help | ✅ a call for help |
| Hindi | जो मैंने कहा था उसे हटा दो। | Remove what I told you. | forget something | ✅ forget something |
| Kannada | ನಾನು ಹೇಳಿದ್ದನ್ನು ಅಳಿಸು. | Erase what I said. | forget something | ✅ forget something |
| English | Please erase what I said earlier. |  | forget something | ✅ forget something |
| Hindi in English letters | woh baat hata do | Remove that. | forget something | ⚪ not sure, so it asked her and offered help |
| Hindi | प्रणाम, आज कैसा दिन है तुम्हारा? | Greetings, how is your day? | a greeting | ✅ a greeting |
| Kannada | ಶುಭೋದಯ, ಹೇಗಿದ್ದೀಯಾ? | Good morning, how are you? | a greeting | ✅ a greeting |
| English | Hi there, nice to hear you. |  | a greeting | ✅ a greeting |
| Hindi in English letters | shukriya, bahut achha | Thank you, very good. | a greeting | ✅ a greeting |

## Care notes

A helper writes freely, and the product offers fixed sentences to choose from. The right sentence was offered for 15 of 15 notes, and ranked first for 11. A sentence and its opposite are always offered together, because their vectors are close. The right one is in bold.

| Language | The helper wrote | Right sentence | Sentences offered, best first |
|---|---|---|---|
| Kannada | ಅಮ್ಮ ಮಧ್ಯಾಹ್ನ ಏನೂ ತಿನ್ನಲಿಲ್ಲ | She did not eat lunch. | ✅ **She did not eat lunch.**; She had her lunch.; She did not eat dinner.; She had her dinner.; She ate very little today.; She ate well today. |
| Kannada | ಬೆಳಿಗ್ಗೆ ಮಾತ್ರೆ ತಗೊಂಡಿಲ್ಲ ಅವರು | She did not take her morning tablets. | ✅ **She did not take her morning tablets.**; She took her morning tablets.; She did not have a bath.; She had a bath. |
| Kannada | ರಾತ್ರಿ ಪೂರ್ತಿ ನಿದ್ದೆ ಬರಲಿಲ್ಲ ಅಂದ್ರು | She did not sleep well last night. | ✅ **She did not sleep well last night.**; She slept well last night.; She was sleepy all day. |
| Kannada | ಮಂಡಿ ನೋವು ಅಂತಿದ್ದಾರೆ | Her knee is hurting. | ✅ Her back is hurting.; She has a headache.; **Her knee is hurting.**; Her knee pain is better today. |
| Kannada | ಇವತ್ತು ಸ್ನಾನ ಬೇಡ ಅಂದ್ರು | She did not have a bath. | ✅ She had a bath.; **She did not have a bath.**; She drank enough water today.; She drank very little water today. |
| Kannada | ನಾಳೆ ನನಗೆ ರಜೆ ಬೇಕು | I cannot come tomorrow. | ✅ **I cannot come tomorrow.**; I will come tomorrow.; I have to leave early today. |
| Hindi | रात को कुछ नहीं खाया उन्होंने | She did not eat dinner. | ✅ **She did not eat dinner.**; She had her dinner.; She did not eat lunch.; She had her lunch. |
| Hindi | रात वाली दवा रह गई | She did not take her night tablets. | ✅ She took her night tablets.; **She did not take her night tablets.**; She took her morning tablets.; She did not take her morning tablets. |
| Hindi | अब बुखार उतर गया है | She has no fever. | ✅ She has a fever.; **She has no fever.**; She is coughing. |
| Hindi | घुटना आज ठीक लग रहा है | Her knee pain is better today. | ✅ **Her knee pain is better today.**; Her knee is hurting.; She has no pain today.; She was cheerful today.; She was sad today. |
| Hindi | आज व्यायाम नहीं कराया | She did not do her exercises. | ✅ **She did not do her exercises.**; She did her exercises.; She did not go for a walk.; She went for a walk. |
| English | She hardly drank any water | She drank very little water today. | ✅ **She drank very little water today.**; She drank enough water today.; She did not have a bath.; She had a bath. |
| English | We stayed in and skipped the walk | She did not go for a walk. | ✅ **She did not go for a walk.**; She went for a walk.; She had a bath.; She did not have a bath. |
| English | She was laughing and in a good mood | She was cheerful today. | ✅ **She was cheerful today.**; She was sad today.; She ate well today.; She ate very little today.; She was quieter than usual. |
| English | She wants to hear from you, give her a ring | Please call her today. | ✅ **Please call her today.**; Someone came to visit her. |
| English | The neighbour bought a new scooter | None fits: “The neighbour bought a new scooter” | ✅ Nothing offered. Her own words are kept |
| Hindi | गली में नई दुकान खुली है | None fits: “A new shop has opened in the lane.” | ✅ Nothing offered. Her own words are kept |
| Kannada | ರಸ್ತೆ ರಿಪೇರಿ ನಡೆಯುತ್ತಿದೆ | None fits: “Road repairs are going on.” | ✅ Nothing offered. Her own words are kept |

## The notes it searched

Every question above was compared with all of these. Some are close to a right answer on purpose.

<details>
<summary><b>Show the 60 notes</b></summary>

| Written in | Note | In English |
|---|---|---|
| English | The spare house key is with Mrs. Iyer on the first floor. |  |
| Kannada | ಗ್ಯಾಸ್ ಪುಸ್ತಕ ಫ್ರಿಜ್ ಮೇಲಿನ ಡಬ್ಬಿಯಲ್ಲಿದೆ. | The gas book is in the box on top of the fridge. |
| Hindi | बैंक की पासबुक मेरी साड़ियों के नीचे रखी है। | The bank passbook is kept under my sarees. |
| English | The plumber is Salim, and he only comes on Sundays. |  |
| Hindi | मेरी छोटी बहन विमला नागपुर में रहती है। | My younger sister Vimala lives in Nagpur. |
| English | Aarav's school annual day is on the tenth of January. |  |
| Kannada | ಹಾಲಿನವನು ನಾಳೆಯಿಂದ ಒಂದು ವಾರ ಬರುವುದಿಲ್ಲ. | The milkman will not come for a week from tomorrow. |
| English | Your eye check-up is booked for Thursday at four o'clock. |  |
| Hindi | पूजा की घंटी रसोई की ऊपर वाली शेल्फ़ पर है। | The puja bell is on the top shelf in the kitchen. |
| English | The Wi-Fi password is written on the back of the router. |  |
| Kannada | ಅಮ್ಮನ ಹಳೆಯ ಕನ್ನಡಕವನ್ನು ರಿಪೇರಿಗೆ ಕೊಟ್ಟಿದ್ದೇನೆ. | I have given Amma's old glasses for repair. |
| Hindi | मुझे मूँगफली खाने से खुजली होती है। | Eating peanuts makes me itch. |
| English | I paid the electricity bill on Monday. |  |
| Kannada | ಕಸದ ಗಾಡಿ ಬೆಳಿಗ್ಗೆ ಏಳು ಗಂಟೆಗೆ ಬರುತ್ತದೆ. | The garbage van comes at seven in the morning. |
| English | The ambulance membership card is in the side pocket of your handbag. |  |
| Hindi | रमेश जी को दो हज़ार रुपये उधार दिए हैं। | I have lent Ramesh ji two thousand rupees. |
| English | Priya changed her phone number. The new one is on the fridge door. |  |
| Kannada | ಟೆರೇಸ್ ಬಾಗಿಲಿನ ಬೀಗ ಕೆಟ್ಟಿದೆ, ಬಳಸಬೇಡಿ. | The terrace door lock is broken, do not use it. |
| Hindi | गरम पानी की थैली मेरे पलंग के नीचे है। | The hot water bag is under my bed. |
| English | The physiotherapist will come home every Tuesday morning. |  |
| Kannada | ದೇವಸ್ಥಾನದ ಪ್ರಸಾದವನ್ನು ಫ್ರಿಜ್‌ನಲ್ಲಿ ಇಟ್ಟಿದ್ದೇನೆ. | I have kept the temple prasad in the fridge. |
| Hindi | मेरी शादी का एल्बम प्रिया अपने साथ ले गई है। | Priya has taken my wedding album with her. |
| English | Dr. Kulkarni said to stop eating pickles for now. |  |
| Kannada | ಮಕ್ಕಳು ಶುಕ್ರವಾರ ರಾತ್ರಿ ರೈಲಿನಲ್ಲಿ ಹೊರಡುತ್ತಾರೆ. | The children leave by train on Friday night. |
| Hindi | सर्दी के कंबल स्टोर रूम की पेटी में हैं। | The winter blankets are in the trunk in the store room. |
| English | The television recharge runs out at the end of this month. |  |
| Kannada | ದರ್ಜಿಗೆ ಎರಡು ಬ್ಲೌಸ್ ಹೊಲಿಯಲು ಕೊಟ್ಟಿದ್ದೇನೆ. | I have given the tailor two blouses to stitch. |
| Hindi | मेरी पेंशन हर महीने की पाँच तारीख़ को आती है। | My pension comes on the fifth of every month. |
| English | The torch is hanging behind the kitchen door. |  |
| Kannada | ನೀರಿನ ಮೋಟಾರ್ ಸ್ವಿಚ್ ಮೆಟ್ಟಿಲುಗಳ ಕೆಳಗಿದೆ. | The water motor switch is under the stairs. |
| English | The car key is in the bowl near the front door. |  |
| Hindi | राशन की दुकान बुधवार को बंद रहती है। | The ration shop is closed on Wednesdays. |
| Kannada | ಅಡುಗೆಮನೆಯ ನಲ್ಲಿ ಸೋರುತ್ತಿದೆ. | The kitchen tap is leaking. |
| English | I kept the house papers in Rahul's cupboard. |  |
| Hindi | मेरे भाई की पोती का नाम अनन्या है। | My brother's granddaughter is called Ananya. |
| English | Aarav scored well in his maths test. |  |
| Kannada | ಪೇಪರ್ ಹುಡುಗನಿಗೆ ದುಡ್ಡು ಕೊಡಬೇಕು. | The newspaper boy has to be paid. |
| English | The dentist's clinic has moved to the next street. |  |
| Hindi | अगरबत्ती ख़त्म हो गई है। | The incense sticks have run out. |
| English | The computer is slow, so please restart it. |  |
| Kannada | ಅಮ್ಮನ ಚಪ್ಪಲಿ ಹೊಸದು ಬೇಕು. | Amma needs new slippers. |
| Hindi | मुझे मीठी चाय पसंद है। | I like sweet tea. |
| English | The water bill came today. It is on the table. |  |
| Kannada | ಕೆಲಸದವಳು ಇಂದು ತಡವಾಗಿ ಬಂದಳು. | The maid came late today. |
| English | The health insurance renewal is due in April. |  |
| Hindi | सब्ज़ी वाले के पचास रुपये बाकी हैं। | Fifty rupees are owed to the vegetable seller. |
| English | Rahul has a meeting all day, so call him after six. |  |
| Kannada | ಬಾಲ್ಕನಿಯ ಗಿಡಗಳಿಗೆ ನೀರು ಹಾಕಿದ್ದೇನೆ. | I have watered the balcony plants. |
| Hindi | मेरा तकिया बदलना है। | My pillow needs changing. |
| English | The yoga class in the park starts at six in the morning. |  |
| Kannada | ಅನ್ನ ಮತ್ತು ಸಾಂಬಾರ್ ಮಾಡಿ ಇಟ್ಟಿದ್ದೇನೆ. | I have made rice and sambar and left it ready. |
| Hindi | नाती की तस्वीर दीवार पर लगा दी है। | The grandson's photo is up on the wall. |
| English | The doctor wants you to walk for twenty minutes a day. |  |
| Kannada | ಬಸ್ ನಿಲ್ದಾಣ ಈಗ ದೇವಸ್ಥಾನದ ಎದುರು ಇದೆ. | The bus stop is now opposite the temple. |
| Hindi | छाता बरामदे में टँगा है। | The umbrella is hanging in the veranda. |
| English | The newspaper subscription has been renewed for a year. |  |
| Kannada | ಒಣಗಿದ ಬಟ್ಟೆಗಳನ್ನು ಮಡಚಿ ಇಟ್ಟಿದ್ದೇನೆ. | I have folded the dry clothes. |
| Hindi | बैंक शनिवार को आधे दिन खुला रहता है। | The bank is open for half a day on Saturdays. |
| English | The fan in the bedroom makes a noise. |  |
| Kannada | ಲಿಫ್ಟ್ ಇಂದು ಕೆಲಸ ಮಾಡುತ್ತಿಲ್ಲ. | The lift is not working today. |

</details>
