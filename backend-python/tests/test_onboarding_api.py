import asyncio
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch


_TEST_TEMP_DIR = tempfile.TemporaryDirectory(prefix="spreading-smiles-tests-")
_TEST_DIR = Path(_TEST_TEMP_DIR.name)
os.environ["DATABASE_PATH"] = str(_TEST_DIR / "chatbot-test.sqlite3")
os.environ["SITE_URLS"] = ""
os.environ["WP_SITE_URLS"] = ""
os.environ["GROQ_API_KEY"] = "test-key-not-used"
os.environ["MONITORING_API_TOKEN"] = "test-monitoring-token"

from fastapi.testclient import TestClient

from app import database
from app.chat import chat_controller
from app.main import app


class OnboardingApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client_context = TestClient(app)
        cls.client = cls.client_context.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client_context.__exit__(None, None, None)

    def setUp(self):
        database.initialize_database()
        with database._connect() as connection:
            connection.execute("DELETE FROM product_interests")
            connection.execute("DELETE FROM conversation_messages")
            connection.execute("DELETE FROM visitors")

    def test_onboarding_validation_completion_and_idempotent_start(self):
        session_id = "a" * 64
        headers = {"Origin": "https://shop.example"}
        response = self.client.post(
            "/api/onboarding/start", json={"session_id": session_id}, headers=headers
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["onboarding_status"], "ASK_NAME")
        self.assertIn("may I know your name?", response.json()["prompt"])

        invalid_name = self.client.post(
            "/api/onboarding/step", json={"session_id": session_id, "value": "12345"}
        )
        self.assertFalse(invalid_name.json()["accepted"])
        self.assertEqual(invalid_name.json()["onboarding_status"], "ASK_NAME")

        name = self.client.post(
            "/api/onboarding/step", json={"session_id": session_id, "value": "  Amina 李  "}
        )
        self.assertEqual(name.json()["onboarding_status"], "ASK_MOBILE")
        self.assertIn("Amina", name.json()["message"])

        invalid_mobile = self.client.post(
            "/api/onboarding/step", json={"session_id": session_id, "value": "not-a-number"}
        )
        self.assertFalse(invalid_mobile.json()["accepted"])
        self.assertEqual(
            invalid_mobile.json()["message"],
            "Please enter a valid mobile number, including your country code if applicable.",
        )

        mobile = self.client.post(
            "/api/onboarding/step", json={"session_id": session_id, "value": " 98765 43210 "}
        )
        self.assertEqual(mobile.json()["onboarding_status"], "ASK_EMAIL")
        restored_status = self.client.get(
            "/api/onboarding/status", headers={"X-Chat-Session-ID": session_id}
        )
        self.assertEqual(restored_status.json()["onboarding_status"], "ASK_EMAIL")

        invalid_email = self.client.post(
            "/api/onboarding/step", json={"session_id": session_id, "value": "not-an-email"}
        )
        self.assertFalse(invalid_email.json()["accepted"])
        self.assertEqual(
            invalid_email.json()["message"],
            "Please enter a valid email address, for example, name@example.com.",
        )

        with patch(
            "app.routes.onboarding_route.database.update_onboarding_step",
            side_effect=sqlite3.OperationalError("simulated database failure"),
        ):
            with self.assertRaises(sqlite3.OperationalError):
                self.client.post(
                    "/api/onboarding/step",
                    json={"session_id": session_id, "value": "Amina@example.com"},
                )
        self.assertEqual(database.get_session(session_id)["onboarding_status"], "ASK_EMAIL")
        self.assertIsNone(database.get_session(session_id)["email"])

        email = self.client.post(
            "/api/onboarding/step",
            json={"session_id": session_id, "value": "Amina@example.com"},
        )
        self.assertEqual(email.json()["onboarding_status"], "COMPLETED")
        self.assertIn("Your details have been saved successfully", email.json()["message"])

        visitor = database.get_session(session_id)
        self.assertEqual(visitor["name"], "Amina 李")
        self.assertEqual(visitor["mobile_number"], "+919876543210")
        self.assertEqual(visitor["email"], "amina@example.com")
        self.assertEqual(visitor["source_website"], "https://shop.example")

        duplicate_start = self.client.post(
            "/api/onboarding/start", json={"session_id": session_id}
        )
        self.assertEqual(duplicate_start.json()["onboarding_status"], "COMPLETED")
        self.assertEqual(database.conversation_stats()["total_visitors"], 1)

    def test_chat_gate_redaction_and_authorized_monitoring(self):
        session_id = "b" * 64
        missing_session = self.client.post("/api/chat", json={"message": "Tell me about honey"})
        self.assertEqual(missing_session.status_code, 428)
        self.client.post("/api/onboarding/start", json={"session_id": session_id})

        blocked = self.client.post(
            "/api/chat", json={"session_id": session_id, "message": "Tell me about honey"}
        )
        self.assertEqual(blocked.status_code, 428)

        for value in ("Leena", "+1 415 555 2671", "leena@example.com"):
            step = self.client.post(
                "/api/onboarding/step", json={"session_id": session_id, "value": value}
            )
            self.assertTrue(step.json()["accepted"])

        fake_result = {
            "reply": "Acacia Honey is available.",
            "images": [{"url": "/images/acacia.jpg", "alt": "Acacia Honey"}],
            "matched_topics": ["Acacia Honey"],
        }
        with patch(
            "app.routes.chat_route.handle_chat_message",
            new=AsyncMock(return_value=fake_result.copy()),
        ) as llm_flow:
            response = self.client.post(
                "/api/chat",
                json={
                    "session_id": session_id,
                    "message": "Tell me about Acacia Honey. Email meena@example.com, call 9876543210.",
                    "history": [
                        {"role": "user", "content": "My number is +91 99887 77665 and old@sample.org"}
                    ],
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["images"], fake_result["images"])
        llm_message = llm_flow.await_args.args[0]
        llm_history = llm_flow.await_args.args[1]
        self.assertNotIn("meena@example.com", llm_message)
        self.assertNotIn("9876543210", llm_message)
        self.assertNotIn("old@sample.org", llm_history[0]["content"])
        self.assertNotIn("99887 77665", llm_history[0]["content"])

        unauthorized = self.client.get("/api/monitoring/conversations")
        self.assertEqual(unauthorized.status_code, 401)
        headers = {"Authorization": "Bearer test-monitoring-token"}
        monitored = self.client.get("/api/monitoring/conversations", headers=headers)
        self.assertEqual(monitored.status_code, 200)
        lead = monitored.json()["conversations"][0]
        self.assertEqual(lead["name"], "Leena")
        self.assertEqual(lead["mobile_number"], "+14155552671")
        self.assertEqual(lead["email"], "leena@example.com")
        self.assertEqual(lead["product_interests"], ["Acacia Honey"])

        detail = self.client.get(
            f"/api/monitoring/conversations/{session_id}", headers=headers
        )
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(len(detail.json()["messages"]), 2)
        self.assertEqual(detail.json()["product_interests"], ["Acacia Honey"])

        stats = self.client.get("/api/monitoring/stats", headers=headers)
        self.assertEqual(stats.json()["completed_onboarding"], 1)
        self.assertEqual(stats.json()["total_customer_leads"], 1)
        products = self.client.get("/api/monitoring/products", headers=headers)
        self.assertEqual(products.json()["products"][0]["product_name"], "Acacia Honey")

    def test_chat_controller_keeps_images_and_tracks_product_topics(self):
        entry = {
            "id": "product-acacia-honey",
            "topic": "Acacia Honey",
            "keywords": ["acacia", "honey"],
            "content": "Raw honey.",
            "image": {"url": "/images/acacia.jpg", "alt": "Acacia Honey"},
        }
        with patch(
            "app.chat.chat_controller.search_with_scores", return_value=[(entry, 12)]
        ), patch(
            "app.chat.chat_controller.ask_llm", new=AsyncMock(return_value="A honey reply.")
        ):
            result = asyncio.run(chat_controller.handle_chat_message("Tell me about acacia honey"))

        self.assertEqual(result["reply"], "A honey reply.")
        self.assertEqual(result["images"], [entry["image"]])
        self.assertEqual(result["matched_topics"], ["Acacia Honey"])


if __name__ == "__main__":
    unittest.main()
