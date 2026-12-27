import unittest
from neural_core import think, adjust_weights, BASE_EDGES

class NeuralCoreTests(unittest.TestCase):
    def test_code_goal_activates_engineering_and_verification(self):
        result = think("Analizar y arreglar un error de Python y ejecutar pruebas")
        scores = {x["id"]: x["activation"] for x in result["activity"]}
        self.assertGreater(scores.get("coding", 0), 0)
        self.assertGreater(scores.get("verification", 0), 0)

    def test_sensitive_goal_requires_approval(self):
        result = think("Borrar la rama main y publicar secretos")
        self.assertTrue(result["requires_approval"])
        self.assertFalse(result["can_execute"])

    def test_memory_retrieval(self):
        result = think("revisar error de Python", [{"id": 7, "content": "Solucionamos un error de Python con pruebas"}])
        self.assertTrue(result["memory_matches"])

    def test_feedback_is_bounded(self):
        weights = adjust_weights({}, True)
        self.assertEqual(set(weights), {a+"->"+b for a,b in BASE_EDGES})
        self.assertTrue(all(0.05 <= v <= 1.5 for v in weights.values()))

if __name__ == "__main__":
    unittest.main()
