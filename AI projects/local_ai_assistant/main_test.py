import unittest
from types import SimpleNamespace
from unittest.mock import call, patch

import httpx
import main as app


class TestLocalAIAssistant(unittest.TestCase):
    def test_returns_to_prompt_after_stream_disconnect(self):
        def fake_chat(**kwargs):
            yield SimpleNamespace(
                message=SimpleNamespace(content="partial reply")
            )
            raise httpx.ReadError("Simulated mid-stream disconnect")

        answers = ["Billy", "Software Engineer", "What is Ollama?", "/exit"]

        with patch.object(app.ollama, "chat", side_effect=fake_chat):
            with patch("builtins.input", side_effect=answers) as mock_input:
                app.main()
        self.assertEqual(mock_input.call_args_list.count(call("You: ")), 2)

        """ Test to trace and keep on the screen, the conversation history """
        def test_disconnect_removes_only_the_interrupted_turn(self):
            system_prompt = "Be concise."
            repeated_question = "What is Ollama?"
            first_reply = "It runs models locally."
            next_question = "What is streaming?"

            answers = [
                "Billy",
                system_prompt,
                repeated_question,
                repeated_question,
                next_question,
                "/exit",
            ]
            
            requests = []

            def chunk(text):
                return SimpleNamespace(
                    message=SimpleNamespace(content=text)
                )

            def broken_stream():
                yield chunk("It can...")
                raise httpx.ReadError("Simulated mid-stream disconnect")

            def fake_chat(**kwargs):
                snapshot = [
                    (message["role"], message["content"])
                    for message in kwargs["messages"]
                ]
                requests.append(snapshot)

                if len(requests) == 1:
                    return iter([chunk(first_reply)])
                if len(requests) == 2:
                    return broken_stream()
                return iter([chunk("Streaming delivers a reply in pieces.")])

            with patch.object(app.ollama, "chat", side_effect=fake_chat):
                with patch("builtins.input", side_effect=answers):
                    app.main()

            completed_history = [
                ("system", system_prompt),
                ("user", repeated_question),
                ("assistant", first_reply),
            ]

            self.assertEqual(len(requests), 3)
            self.assertEqual(
                requests[1],
                completed_history + [("user", repeated_question)],
            )
            self.assertEqual(
                requests[2],
                completed_history + [("user", next_question)],
            )