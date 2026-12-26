"""Checks tracks.csv and prints the headline numbers."""
import csv, pathlib
rows = list(csv.DictReader(open(pathlib.Path(__file__).resolve().parent / 'tracks.csv')))
g = [int(r['gold_7eleven']) for r in rows]; c = [int(r['cyan_other']) for r in rows]
assert len(rows) == 140 and all(int(r['active']) == a + b for r, a, b in zip(rows, g, c))
print(f"samples: {len(rows)} (4 per second)")
print(f"gold share of track-moments: {sum(g) / (sum(g) + sum(c)):.1%}")
print(f"samples with at least one gold: {sum(1 for x in g if x) / len(g):.1%}")
print(f"peak active tracks: {max(a + b for a, b in zip(g, c))}")
