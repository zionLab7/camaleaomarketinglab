from unittest import TestCase
from unittest.mock import patch
import json
import brand
from prompt_context import compact, focused


class ContextTests(TestCase):
    def test_preferences(self):
        agents = dict(brand.DEFAULT["agents"], analyst="Métrica semanal", reviewer="Auditar contraste")
        with patch.object(brand, "get", return_value=dict(brand.DEFAULT, agents=agents)):
            analyst = brand.direction("analyst")
            self.assertIn("Métrica semanal", analyst)
            self.assertNotIn("Auditar contraste", analyst)
            self.assertIn("Auditar contraste", brand.direction("reviewer"))
            self.assertIn(brand.DEFAULT["constraints"], analyst)
            self.assertLess(len(analyst), len(brand.direction()))

    def test_resume(self):
        data = dict(context=dict(decision={"a": 1}, signals=["evidência"], assets=[1]),
                    previous=dict(strategist={"a": 1}), revision_feedback=["corrigir"])
        packet = focused("reviewer", data)
        self.assertEqual(packet["context"], {"signals": ["evidência"]})
        self.assertEqual(packet["previous"], data["previous"])
        self.assertEqual(packet["revision_feedback"], ["corrigir"])
        data["context"]["assets"] = [2]
        self.assertEqual(packet, focused("reviewer", data))
        self.assertEqual(focused("art-director", data)["context"]["assets"], [2])
        data["previous"]["strategist"] = {"a": True}
        self.assertIn("decision", focused("reviewer", data)["context"])
        self.assertEqual(json.loads(compact(data)), data)
