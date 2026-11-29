"""Fixes made after the dev-split error analysis (29/11/2026).

Each fix is a general rule found by studying the dev split's largest errors.
The sentences below are new: none of them is one of the 88 evaluation
messages, so these tests check the rule, not a memorised message.
"""
import csv
from pathlib import Path
import unittest

from engine.engine import Engine
from engine.perception.text_estimator import estimate_text


NEW_SENTENCES = {
    "helpless_en": "Honestly, I don't know what to do anymore.",
    "helpless_en_full": "I do not know what to do now.",
    "doubt_arrival": "Will my parcel ever arrive?",
    "broken_promise": "The courier was supposed to come on Monday.",
    "broken_promise_plural": "The vouchers were supposed to be in the box.",
    "bank_threat": "If this isn't refunded soon I will dispute the charge.",
    "bank_threat_pt": "Vou contestar o pagamento se não resolverem isto.",
    "refund_to_bank": "Please send the refund to my bank account.",
    "bank_card": "I paid with my bank card yesterday.",
    "concessive_still": "Still, the courier was really friendly, thanks.",
    "repeated_still": "Great, it's still broken.",
}


class DevErrorAnalysisFixTests(unittest.TestCase):
    def test_new_sentences_are_not_evaluation_messages(self):
        path = (
            Path(__file__).resolve().parent.parent
            / "engine" / "evaluation" / "data" / "messages.csv"
        )
        with path.open("r", encoding="utf-8", newline="") as stream:
            texts = {row["text"].strip().lower() for row in csv.DictReader(stream)}
        for name, sentence in NEW_SENTENCES.items():
            with self.subTest(name=name):
                self.assertNotIn(sentence.strip().lower(), texts)

    def test_helplessness_without_feeling_words_reads_as_fear(self):
        for name in ("helpless_en", "helpless_en_full"):
            with self.subTest(name=name):
                estimate = estimate_text(NEW_SENTENCES[name])
                self.assertLess(estimate.valence, -0.3)
                self.assertEqual(estimate.label, "fear")

    def test_doubt_about_arrival_is_negative(self):
        estimate = estimate_text(NEW_SENTENCES["doubt_arrival"])
        self.assertLess(estimate.valence, -0.3)

    def test_broken_promise_is_negative(self):
        for name in ("broken_promise", "broken_promise_plural"):
            with self.subTest(name=name):
                self.assertLess(estimate_text(NEW_SENTENCES[name]).valence, -0.3)

    def test_threat_to_involve_the_bank_escalates(self):
        for name in ("bank_threat", "bank_threat_pt"):
            with self.subTest(name=name):
                engine = Engine()
                engine.reset()
                self.assertEqual(engine.process(NEW_SENTENCES[name])["action"], "ESCALATE")

    def test_ordinary_bank_mentions_do_not_escalate(self):
        for name in ("refund_to_bank", "bank_card"):
            with self.subTest(name=name):
                engine = Engine()
                engine.reset()
                self.assertNotEqual(
                    engine.process(NEW_SENTENCES[name])["action"], "ESCALATE"
                )

    def test_concessive_still_is_not_sarcasm(self):
        estimate = estimate_text(NEW_SENTENCES["concessive_still"])
        self.assertNotIn("possible_sarcasm", estimate.flags)
        self.assertGreater(estimate.valence, 0.3)

    def test_still_about_a_repeated_problem_can_still_be_sarcasm(self):
        estimate = estimate_text(NEW_SENTENCES["repeated_still"])
        self.assertIn("possible_sarcasm", estimate.flags)
        self.assertLess(estimate.valence, -0.3)

    def test_sad_low_energy_customer_gets_empathy_not_a_transfer(self):
        engine = Engine()
        engine.reset()
        actions = [
            engine.process(text)["action"]
            for text in (
                "I feel so let down by this purchase.",
                "I'm tired of waiting for my refund.",
                "I doubt my refund will ever arrive.",
            )
        ]
        self.assertEqual(actions, ["ANSWER_EMPATHIC"] * 3)

    def test_agitated_persistent_customer_still_reaches_a_person(self):
        engine = Engine()
        engine.reset()
        actions = [
            engine.process(text)["action"]
            for text in (
                "I'm really annoyed, my refund hasn't come through!",
                "This is so frustrating, I've waited two weeks!",
                "Seriously annoyed now, where is my refund?!",
            )
        ]
        self.assertIn(actions[-1], ("OFFER_HUMAN", "ESCALATE"))


if __name__ == "__main__":
    unittest.main()
