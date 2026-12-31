import unittest
from datetime import date
from search_viral_new_location.core import Candidate, Criteria, evaluate, keyword_matrix

C = Criteria(city="Semarang", category="cafe", since=date(2026,12,1), require_viral=True,
             exclude=["Old Cafe"])
GOOD = dict(name="New Cafe", city="Semarang", address="Jl. A 1", district="Tembalang",
            evidence_url="https://example.com/post", evidence_date="2026-12-10",
            opening_evidence="Grand opening today", maps_url="https://maps.example.com/x",
            viral_signal="queue out the door")

class TestCore(unittest.TestCase):
    def test_plan_covers_platforms(self):
        rows = keyword_matrix(C); self.assertEqual(len(rows), 40)
        self.assertTrue(all("Semarang" in r["query"] for r in rows))
    def test_valid_candidate(self):
        r = evaluate([Candidate(**GOOD)], C); self.assertEqual(len(r["valid"]), 1)
    def test_promo_only_rejected(self):
        bad = {**GOOD, "opening_evidence": "Promo discount this week"}
        r = evaluate([Candidate(**bad)], C); self.assertEqual(len(r["rejected"]), 1)
    def test_wrong_city_rejected(self):
        r = evaluate([Candidate(**{**GOOD, "city": "Jakarta"})], C)
        self.assertEqual(len(r["rejected"]), 1)
    def test_duplicate_and_excluded_rejected(self):
        r = evaluate([Candidate(**GOOD), Candidate(**GOOD),
                      Candidate(**{**GOOD, "name": "Old Cafe"})], C)
        self.assertEqual((len(r["valid"]), len(r["rejected"])), (1, 2))
    def test_missing_maps_needs_check(self):
        r = evaluate([Candidate(**{**GOOD, "maps_url": "", "address": "", "district": ""})], C)
        self.assertEqual(len(r["needs_check"]), 1)
    def test_old_evidence_rejected(self):
        r = evaluate([Candidate(**{**GOOD, "evidence_date": "2026-01-01"})], C)
        self.assertEqual(len(r["rejected"]), 1)
if __name__ == "__main__": unittest.main()
