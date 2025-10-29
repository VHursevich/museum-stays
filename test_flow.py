from gallery.analysis import compute, read
from gallery.strip import plot
from pathlib import Path
from collections import Counter
import json, unittest, random


class Traffic(unittest.TestCase):
    def test_boundaries(self):
        r = compute([("p", 0, "a"), ("p", 30, "b"), ("p", 61, "c")])
        self.assertEqual(r["visits"], 2)
        self.assertEqual(r["rooms"][0]["visitor_minutes"], 30)
        self.assertEqual(len(r["transitions"]), 1)

    def test_turnover(self):
        r = compute(
            [("a", 0, "hall"), ("b", 5, "hall"), ("a", 5, "other"), ("b", 7, "other")]
        )
        self.assertEqual(r["rooms"][0]["peak"], 1)

    def test_collision(self):
        r = compute(
            [("ticket123", 0, "a"), ("ticket123", 0, "b"), ("ticket123", 5, "c")]
        )
        self.assertEqual(r["unknown_minutes"], 5)
        self.assertFalse(r["intervals"])
        self.assertNotIn("ticket123", json.dumps(r))

    def test_duplicates(self):
        r = compute([("a", 0, "a")] * 4 + [("a", 1, "a")])
        self.assertEqual(r["merged"], 3)
        self.assertEqual(r["rooms"][0]["visitor_minutes"], 1)
        self.assertFalse(r["transitions"])

    def test_plot(self):
        s = plot(compute([("x", 1, "<script>")]))
        self.assertNotIn("<script>", s)

    def test_example(self):
        with Path("sample/day.csv").open() as f:
            r = compute(read(f), limit=6)
        self.assertEqual(plot(r), Path("sample/day.svg").read_text())
        self.assertEqual((r["visits"], r["unknown_minutes"]), (46, 81))

    def test_sweep_vs_expansion(self):
        rng = random.Random(75)
        for _ in range(50):
            data = []
            timeline = Counter()
            for person in range(8):
                times = sorted(rng.sample(range(100), 6))
                for j, t in enumerate(times):
                    room = rng.choice("abc")
                    data.append((person, t, room))
                    if j < 5 and times[j + 1] - t <= 30:
                        timeline.update((room, i) for i in range(t, times[j + 1]))
            rng.shuffle(data)
            r = compute(data)
            actual = {
                (row["room"], i): row["people"]
                for row in r["intervals"]
                for i in range(row["t"], row["until_minute"])
            }
            self.assertEqual(actual, dict(timeline))
