# Instructions for human raters

## Before you begin

Read `consent_form.md`. Use an anonymous rater ID, for example `R01`.

- **With the rating tool** (Python installed): open a terminal in the
  `affective_project` folder and run `py -3.12 -m engine.evaluation.rate --rater R01`
  (on Mac/Linux: `python3 -m engine.evaluation.rate --rater R01`). The tool can
  resume: it skips messages already saved in that rater's CSV.
- **With a spreadsheet** (no Python needed): fill a copy of
  `sam_ratings_template.csv`, going down the rows in order (each conversation is
  in turn order, so earlier rows are the context), and send it back named
  `R01.csv`.
Rate independently; do not discuss messages or ratings with other raters until
everyone has finished. The tool does not show engine estimates or predictions.

## What to rate

Rate the emotion the customer **expresses in the message**, using earlier turns
only as context. Do not rate what you personally would feel in the situation.
Use the whole message, including punctuation, emojis, and the conversation
history, but do not assume facts that are not stated.

The Self-Assessment Manikin (SAM) uses three 9-point dimensions:

- **Valence / pleasure:** 1 = very unpleasant or negative; 9 = very pleasant or
  positive.
- **Arousal / activity:** 1 = very calm or low-energy; 9 = very activated,
  excited, or agitated.
- **Dominance / control:** 1 = very powerless or lacking control; 9 = very
  much in control.

Choose the best-fitting label from exactly these seven: `neutral`, `calm`,
`joy`, `anger`, `frustration`, `fear`, `sadness`.
Then choose the support action you think is most appropriate as the
assistant's next step:

- `ANSWER`: a normal, factual answer.
- `ANSWER_EMPATHIC`: an answer that also acknowledges the customer's feelings.
- `ASK_CLARIFICATION`: ask what the customer means before answering.
- `OFFER_HUMAN`: offer a transfer to a human colleague, which the customer can
  accept or decline.
- `ESCALATE`: hand the case to a human immediately, as a priority, without
  asking first.
- `CLOSE_POSITIVE`: end the conversation on a positive note.

Choose `ESCALATE` rather than `OFFER_HUMAN` only when the situation is urgent:
a threat of legal action or of contacting the police or a consumer authority,
insults or abuse, a risk to someone's safety, or anger that stays very strong
over several messages. For example, *"Could someone from your team call me
about this?"* is `OFFER_HUMAN`, while *"Your courier threatened me at my
door"* is `ESCALATE`. The kit names both actions but does not define them; this
distinction is the project's own design decision.

Use the middle of a scale when the expression is mixed or neither strongly
positive nor negative. A clear neutral information request can have a moderate
rating; low valence/arousal is not the same as uncertainty. If a message is
ambiguous, rate the expression as written and add a short optional comment if
that helps explain your choice.

## Time and comments

There are 88 messages in short conversations. Allow about 20-30 minutes and
take breaks if needed. Comments are optional; keep them brief and do not enter
personal information, names, email addresses, or real order/account numbers.
