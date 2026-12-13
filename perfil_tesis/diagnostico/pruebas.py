"""Pruebas de límites y de la implementación con listas ficticias independientes."""

import unittest
from itertools import product
from math import log2
import pandas as pd
from analizar import recent
from ejemplos import combined, ndcg, GAIN_Y1, GAIN_Y2


class Pruebas(unittest.TestCase):
    def test_codigos(self):
        self.assertEqual([combined(*y) for y in product(range(3), range(2))], list(range(6)))

    def test_ideal_inverso(self):
        grades = {i: i for i in range(6)}
        self.assertEqual(ndcg(grades, range(5, -1, -1)), 1)
        self.assertAlmostEqual(ndcg(grades, range(6)), (1 / log2(3) + 1) / (5 + 4 / log2(3) + 1.5))

    def test_corta_y_empates(self):
        self.assertEqual(ndcg({"a": 5}, "a"), 1)
        self.assertAlmostEqual(ndcg({"a": 0, "b": 4}, "ab"), 1 / log2(3))
        self.assertEqual(ndcg({"a": 5, "b": 5, "c": 1}, "bac"), 1)

    def test_principales(self):
        grades = {"a": 2, "b": 2, "c": 1}
        self.assertEqual(ndcg(grades, "bac", GAIN_Y1), 1)
        self.assertLess(ndcg(grades, "cab", GAIN_Y1), 1)

    def test_ideal_nulo(self):
        for gains in [GAIN_Y1, GAIN_Y2]:
            with self.assertRaises(ValueError):
                ndcg({"a": 0, "b": 0}, "ab", gains)
        with self.assertRaises(ValueError):
            ndcg({"a": 0}, "a")

    def test_ejemplo(self):
        for scores, order in [
            ((0.2746, 0.1738, 0.3869), "GRDP"),
            ((0.9430, 0.9639, 0.9197), "PGRD"),
        ]:
            self.assertEqual(round(ndcg(dict(G=0, R=3, P=5, D=0), order), 4), scores[0])
            self.assertEqual(round(ndcg(dict(G=0, R=1, P=2, D=0), order, GAIN_Y1), 4), scores[1])
            self.assertEqual(round(ndcg(dict(G=0, R=1, P=1, D=0), order, GAIN_Y2), 4), scores[2])
        self.assertEqual(round(5 + 3 / log2(3), 4), 6.8928)
        self.assertAlmostEqual(2 * (0.5 + 2 * 0.3) + 0.6, 2.8)

    def test_ventana(self):
        t = pd.Timestamp("2025-06-30T01:00:00-04:00")
        times = t + pd.to_timedelta(pd.Series([-61, -60, -1, 0, 1]), unit="m")
        self.assertEqual(recent(t, times).tolist(), [False, True, True, False, False])


if __name__ == "__main__":
    unittest.main()
