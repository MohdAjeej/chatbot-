import unittest
from unittest.mock import patch

from app.retrieval import search


class RetrievalTests(unittest.TestCase):
    def test_irrelevant_manual_entries_do_not_pass_relevance_filter(self):
        with patch.object(
            search,
            "_manual_entries",
            [{"id": "unrelated", "topic": "Dental Implants", "keywords": [], "content": "Implants."}],
        ), patch.object(search, "_auto_entries", []):
            self.assertEqual(search.search_with_scores("Do you have special offers?"), [])

    def test_generic_special_offers_query_finds_offer_entries(self):
        search.load_knowledge_base()
        matches = search.search_with_scores("Do you have any special offers?")

        self.assertTrue(matches)
        self.assertTrue(all(entry["id"].startswith("offer-") for entry, _ in matches))

    def test_services_question_does_not_match_generic_offer_plural(self):
        search.load_knowledge_base()
        matches = search.search_with_scores("What services do you offer?")

        self.assertTrue(matches)
        self.assertFalse(any(entry["id"].startswith("offer-") for entry, _ in matches))


if __name__ == "__main__":
    unittest.main()
