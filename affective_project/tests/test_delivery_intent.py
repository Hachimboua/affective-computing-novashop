"""Delivery questions must get a delivery answer, not a greeting or a goodbye.

Found while testing the 3D window (29/11/2026): in kit scenario M1, "Hi, how
long does delivery usually take?" was read as a greeting and "Thanks. And can
I change my delivery address?" as a goodbye, because no topic covered general
delivery questions. The sentences below are new, not evaluation messages.
"""
import unittest

from engine.engine import Engine
from engine.perception.intents import detect_intent


class DeliveryIntentTests(unittest.TestCase):
    def test_delivery_questions_have_their_own_topic(self):
        for text, language in (
            ("Hello, how long will delivery take to Porto?", "en"),
            ("Could you update the address for my delivery? It's the delivery address on my account.", "en"),
            ("Qual é o prazo de entrega para os Açores?", "pt"),
            ("Posso alterar a morada de entrega?", "pt"),
        ):
            with self.subTest(text=text):
                self.assertEqual(detect_intent(text, language)[0], "DELIVERY_INFO")

    def test_parcels_and_packages_are_orders(self):
        self.assertEqual(detect_intent("Where is my parcel?", "en")[0], "ORDER_STATUS")
        self.assertEqual(detect_intent("I need to track my package.", "en")[0], "ORDER_STATUS")
        self.assertEqual(detect_intent("My package hasn't arrived.", "en")[0], "DELIVERY_DELAY")

    def test_thanks_with_a_delivery_question_is_answered_not_closed(self):
        engine = Engine()
        engine.reset()
        result = engine.process("Thanks! Can I change the delivery address for my order?")
        self.assertNotEqual(result["action"], "CLOSE_POSITIVE")
        self.assertIn("delivery", result["reply"].lower())

    def test_thanks_for_a_good_delivery_still_closes_positively(self):
        for text in ("Thanks, the delivery was quick!", "Obrigado, a entrega foi rápida."):
            with self.subTest(text=text):
                engine = Engine()
                engine.reset()
                self.assertEqual(engine.process(text)["action"], "CLOSE_POSITIVE")

    def test_a_delay_still_beats_a_general_delivery_question(self):
        text = "The delivery time was promised but my order is late."
        self.assertEqual(detect_intent(text, "en")[0], "DELIVERY_DELAY")


if __name__ == "__main__":
    unittest.main()
