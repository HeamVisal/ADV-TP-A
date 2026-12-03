"""API checks against the real saved model; no training or file writes."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from fastapi.testclient import TestClient

import app as demo


class DemoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.context = TestClient(demo.app)
        cls.client = cls.context.__enter__()
        if not cls.client.get("/api/status").json()["ready"]:
            raise AssertionError("Save the fast-model bundle before running these tests.")
        cls.example = cls.client.get("/api/example").json()["songs"]

    @classmethod
    def tearDownClass(cls):
        cls.context.__exit__(None, None, None)

    def test_website_assets(self):
        for path in ["/", "/styles.css", "/app.js"]:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200)
        self.assertIn("Your next five", self.client.get("/").text)

    def test_status_reports_loaded_model_years(self):
        status = self.client.get("/api/status").json()
        self.assertEqual(status["years"], demo.app.state.recommender.years)
        self.assertEqual(status["year"], status["years"][-1])

    def test_loaded_bundle_matches_saved_training_summary(self):
        summary = json.loads((demo.MODEL_DIR / "run_summary.json").read_text())
        status = self.client.get("/api/status").json()
        self.assertEqual(status["years"], summary.get("years") or [summary["year"]])
        self.assertEqual(status["songs"], summary["retained_songs"])
        self.assertEqual(
            demo.app.state.recommender.history.shape[0], summary["retained_users"]
        )

    def test_search_matches_actual_catalogue(self):
        query = self.example[0]["title"][:8]
        songs = self.client.get("/api/search", params={"q": query}).json()["songs"]
        self.assertGreater(len(songs), 0)
        self.assertLessEqual(len(songs), 12)
        for song in songs:
            # Search accepts words across the title and artist, not only a phrase.
            searchable = (song["title"] + " " + song["artist"]).casefold()
            for word in query.casefold().split():
                self.assertIn(word, searchable)

    def test_search_empty_and_literal_queries(self):
        self.assertEqual(self.client.get("/api/search?q=a").json()["songs"], [])
        self.assertEqual(self.client.get("/api/search?q=%5B%5B%5B").json()["songs"], [])
        self.assertEqual(self.client.get("/api/search", params={"q": "a" * 121}).status_code, 422)

    def test_als_top_five_and_no_model_mutation(self):
        favorites = [song["id"] for song in self.example]
        before = demo.app.state.recommender.model.user_factors.copy()
        response = self.client.post("/api/recommend", json={"favorites": favorites, "mode": "als"})
        self.assertEqual(response.status_code, 200, response.text)
        songs = response.json()["songs"]
        ids = [song["id"] for song in songs]
        self.assertEqual(len(set(ids)), 5)
        self.assertFalse(set(ids) & set(favorites))
        self.assertTrue(all(song["title"] and song["artist"] for song in songs))
        np.testing.assert_array_equal(before, demo.app.state.recommender.model.user_factors)

    def test_popularity_uses_saved_ranking(self):
        favorites = [int(demo.app.state.recommender.popularity[0])]
        response = self.client.post("/api/recommend", json={"favorites": favorites, "mode": "popularity"})
        self.assertEqual(response.status_code, 200)
        ids = [song["id"] for song in response.json()["songs"]]
        expected = [int(i) for i in demo.app.state.recommender.popularity if int(i) not in favorites][:5]
        self.assertEqual(ids, expected)

    def test_duplicate_favorites_and_one_favorite(self):
        favorite = self.example[0]["id"]
        for favorites in [[favorite], [favorite, favorite]]:
            response = self.client.post("/api/recommend", json={"favorites": favorites})
            self.assertEqual(response.status_code, 200, response.text)
            self.assertEqual(len(response.json()["songs"]), 5)
            self.assertNotIn(favorite, [song["id"] for song in response.json()["songs"]])

    def test_invalid_inputs_are_rejected(self):
        invalid = [
            {}, {"favorites": []}, {"favorites": [0] * 6},
            {"favorites": [-1]}, {"favorites": [10**20]},
            {"favorites": [1.5]}, {"favorites": [True]},
            {"favorites": ["1"]}, {"favorites": [0], "mode": "unknown"},
        ]
        for body in invalid:
            with self.subTest(body=body):
                self.assertEqual(self.client.post("/api/recommend", json=body).status_code, 422)


class MissingModelTests(unittest.TestCase):
    def test_missing_bundle_has_actionable_error_and_page_still_loads(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(demo, "MODEL_DIR", Path(directory)):
                with self.assertLogs(level="ERROR"):
                    with TestClient(demo.app) as client:
                        self.assertFalse(client.get("/api/status").json()["ready"])
                        self.assertEqual(client.get("/").status_code, 200)
                        response = client.get("/api/example")
                        self.assertEqual(response.status_code, 503)
                        self.assertIn("training notebook", response.json()["detail"])


if __name__ == "__main__":
    unittest.main()
