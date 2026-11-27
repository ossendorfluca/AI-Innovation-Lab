---
name: avoid-ai-slop
description: Write German or English prose without AI slop - generic filler, inflated significance and typical LLM phrasing. Use when writing or revising text people will read (docs, READMEs, reports, emails, chatbot answers and system prompts, user-facing messages), or when asked to check a text for AI slop / KI-Slop.
---

# Avoid AI slop

## What slop is

German Wikipedia defines *Slop* (KI-Slop) as low-quality media content, text
included, produced with generative AI; like "spam", the term is derogatory
(https://de.wikipedia.org/wiki/Slop). Merriam-Webster's 2025 word of the year
defines it as "digital content of low quality".

For text, the root cause is described in English Wikipedia's editor guide
*Signs of AI writing* (https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing):
language models "regress to the mean" and replace specific facts with generic,
positive statements. Slop is text that sounds finished but says little.

So the goal is not to sound less like an AI. It is to say something specific,
accurate and useful, in the reader's words, as briefly as the content allows.

## How to apply this skill

1. **Before writing:** know the concrete facts you want to convey. If you only
   have a vague impression, find the facts or say plainly what you don't know.
2. **Write plainly:** short declarative sentences, "is"/"has"/"ist"/"hat",
   concrete nouns, numbers, names, examples.
3. **Review pass:** check the draft against the patterns below. For every hit,
   ask what the sentence actually claims. Then either state that claim directly
   or delete the sentence.
4. **Don't just swap synonyms.** Replacing "delve" with "dive into" or an em
   dash with a comma keeps the slop. Fix the sentence, not the word.

Judge by density: one "crucial" is fine; a paragraph with "crucial",
"underscores", "testament" and "fostering" is slop. Wikipedia's guide stresses
that single words are weak evidence and that humans use all of these too.

When checking someone else's text, report the patterns you found with the
sentence and a suggested rewrite. Do not claim the text is AI-generated:
the guide notes that these signs are not proof and that people perform
"no better than random chance" at detecting AI text.

## English patterns

Source: English Wikipedia, *Signs of AI writing*. Word lists are "words to watch",
not banned words.

### Content
- **Inflated significance:** "stands/serves as", "is a testament/reminder",
  "plays a crucial/pivotal/vital/key role", "underscores/highlights the
  importance", "reflects broader trends", "sets the stage for", "indelible
  mark", "deeply rooted", "has shaped the conversation about".
  -> Say what happened or what the thing does. Leave the importance to the reader.
- **Superficial analysis tacked onto a sentence:** a trailing participle such as
  "..., highlighting/underscoring/reflecting/ensuring/fostering/contributing to
  ...", "valuable insights", "aligns/resonates with".
  -> Delete it, or make it its own sentence with evidence.
- **Vague attribution:** "experts argue", "observers have noted", "industry
  reports", "some critics say", "several sources".
  -> Name the source or drop the claim.
- **Vague connection:** "in connection with", "associated with" where a direct
  relation ("caused", "is part of", "was written by") is meant.
- **Formulaic challenges/outlook endings:** "Despite its ..., X faces several
  challenges", "Despite these challenges", "Future outlook".
- **Hedging about missing information:** "while specific details are limited",
  "not widely documented", "based on available information", followed by
  speculation. -> State what is known and stop.
- **Didactic asides:** "it's important to note that", "it is worth mentioning".
  -> Just state the point.
- **Promotional tone:** "boasts", "vibrant", "rich", "profound", "nestled",
  "in the heart of", "seamless", "cutting-edge".

### Language
- **AI vocabulary in clusters:** "additionally", "delve", "crucial", "pivotal",
  "showcase", "tapestry", "testament", "underscore", "landscape" (abstract),
  "intricate", "interplay", "meticulous", "enhance", "foster", "leverage",
  "multifaceted", "align with", "quietly", "steady", "matters".
- **Avoiding plain "is/are":** "serves as", "stands as", "functions as",
  "represents", "boasts", "features", "offers" where "is" or "has" is meant.
- **Negative parallelisms:** "not just X, but also Y", "it's not X, it's Y",
  "Y rather than X", "no X, no Y, just Z". -> State Y.
- **Rule of three:** reflexive triads of adjectives or short phrases that add
  rhythm, not information. Use the number of items the content has.
- **Elegant variation:** cycling synonyms for the same thing ("the company",
  "the firm", "the organisation"). Repeat the clearest term.
- **Summary endings:** "In summary", "In conclusion", "Overall", or a final
  sentence restating the paragraph.

### Formatting
- Em dashes used in place of commas, colons or parentheses (and, in models
  tuned to avoid them, very many commas and short sentences instead).
- Bold scattered through prose; lists where every item starts with a bold label.
- Title Case Headings, emoji in headings or list items, "X and Y" headings.
- Markdown in places that don't render it (emails, plain-text fields, wikitext).
- Unfilled placeholders: "[Insert ...]", "2025-XX-XX", "example.com".

### Chatbot talk left in the text
- "Certainly!", "Great question!", "I hope this helps", "Let me know if ...",
  "Would you like me to ...", "Here's a ...", "As an AI language model".
- Assurances about the process instead of the result: "carefully reviewed",
  "ensures accuracy", "while preserving the original meaning".

## German patterns

The Wikipedia sources list no German phrasing. These are common German
equivalents, compiled for this skill rather than taken from a source; apply
the same density rule.

- **Bedeutungsaufblähung:** "spielt eine entscheidende/zentrale/maßgebliche
  Rolle", "ist ein Zeugnis für", "unterstreicht die Bedeutung", "setzt
  Maßstäbe", "prägt nachhaltig", "nicht zuletzt".
- **Modevokabular:** "eintauchen", "facettenreich", "vielschichtig",
  "ganzheitlich", "nahtlos", "Mehrwert", "bereichern", "fördern",
  "Landschaft" (abstrakt), "Reise" (als Metapher), "spannend", "essenziell".
- **Floskeln:** "In der heutigen schnelllebigen Welt", "Es ist wichtig zu
  beachten, dass", "Es sei darauf hingewiesen", "Zusammenfassend lässt sich
  sagen", "Alles in allem", "Fazit:" am Ende eines kurzen Textes.
- **Konstruktionen:** "nicht nur ..., sondern auch ...", "Es geht nicht um X,
  sondern um Y", Dreierketten aus Adjektiven, Nominalstil statt Verben
  ("die Durchführung der Untersuchung erfolgt" statt "wir untersuchen").
- **Anglizismen und Lehnübersetzungen:** "macht Sinn", "am Ende des Tages",
  "einen Unterschied machen", "proaktiv", "adressieren" (im Sinn von "angehen").
- **Formatierung:** Gedankenstriche statt Komma oder Doppelpunkt, englische
  Anführungszeichen “...” statt „...“, Fettdruck mitten im Fließtext.
- **Chatbot-Ton:** "Gerne!", "Natürlich!", "Tolle Frage!", "Ich hoffe, das
  hilft", "Lass mich wissen, wenn ...", "Hier ist ...".

## Before and after

English:
> The CT scan serves as a pivotal diagnostic tool, offering valuable insights
> into the body's intricate structures while ensuring patient comfort.

> A CT scan takes cross-sectional X-ray images of the body. The scan itself
> is painless and takes 10-20 minutes.

German:
> Die Computertomografie spielt eine entscheidende Rolle in der modernen
> Diagnostik und ermöglicht nicht nur präzise, sondern auch ganzheitliche
> Einblicke.

> Bei einer Computertomografie wird der Körper schichtweise geröntgt. So lassen
> sich zum Beispiel Lage und Größe eines Tumors bestimmen.

## The Gemini chatbot

A condensed version of these rules is part of `SYSTEM_PROMPT` in `chatbot.py`
("Writing style" section). When you change the patterns here, update that
section too. Keep it short there: it is sent with every question to a small
model, so include only patterns that show up in short patient answers.

Siemon talks to patients who may be nervous, so the tone should be warm.
Slop is empty or inflated language, not friendliness. But the facts from the
excerpts always come first: style rules must never outweigh the grounding
instructions, and the prompt must not contain example sentences with facts
the documents don't have (the model copies them). In the chatbot prompt:

- Allowed: a short, natural acknowledgement ("Das fragen viele."), "gern"
  in a real sentence ("Das Team an der Anmeldung hilft Ihnen gern."), one
  reassuring detail, a short good wish at the end.
- Still banned: empty praise ("Great question!"), generic offers ("Feel free
  to ask", "I hope this helps"), summaries of the answer, inflated phrases.
- Don't tighten the length or style rules back to "start with the answer
  itself, no closing sentence": that made the answers sound cold.
- Don't let the warmth turn into a formula either. A good wish after every
  answer ("Alles Gute für Ihre Untersuchung!") is its own tic. The prompt
  tells Gemini to vary openings and closings, to skip the closing most of
  the time, and to wish the patient well at most once per conversation.

## Limits

- Don't overcorrect into a new tic: all-short sentences, no transitions at all,
  or awkward repetition are not better.
- Technical writing may legitimately need lists, bold UI labels or headings;
  the problem is formatting that replaces content, not formatting itself.
- Keep quotations, names and the user's own wording unchanged unless asked.
