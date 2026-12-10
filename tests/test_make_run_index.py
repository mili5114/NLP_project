import json
import tempfile
import unittest
from pathlib import Path

from scripts.make_run_index import main


class MakeRunIndexTests(unittest.TestCase):
    def test_expected_task_list_supports_a_complete_pilot_subset(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            batch = root / "pilot"
            tasks = ["travel_itinerary_planning/adventure_trip", "message_decoder/multi_step_decoding_challenge"]
            expected_path = root / "pilot_tasks.json"
            expected_path.write_text(json.dumps(tasks), encoding="utf-8")
            for task in tasks:
                for condition in ("D", "E"):
                    episode = batch / "DEV" / condition / task.replace("/", "_") / "episode.json"
                    episode.parent.mkdir(parents=True, exist_ok=True)
                    episode.write_text(json.dumps({
                        "task_id": task, "split": "DEV", "condition": condition,
                        "status": "completed", "termination_reason": "answer",
                    }), encoding="utf-8")

            output = batch / "index.jsonl"
            result = main([
                str(batch), "--split", "DEV", "--conditions", "D", "E",
                "--expected-tasks-file", str(expected_path), "--out", str(output),
            ])
            self.assertEqual(result, 0)
            rows = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(rows), 4)
            self.assertEqual({(row["task_id"], row["condition"]) for row in rows},
                             {(task, cond) for task in tasks for cond in ("D", "E")})

    def test_expected_task_list_rejects_duplicates(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            batch = root / "pilot"
            episode = batch / "DEV" / "D" / "task_a" / "episode.json"
            episode.parent.mkdir(parents=True)
            episode.write_text(json.dumps({
                "task_id": "task/a", "split": "DEV", "condition": "D",
                "status": "completed", "termination_reason": "answer",
            }), encoding="utf-8")
            expected_path = root / "tasks.json"
            expected_path.write_text('["task/a", "task/a"]', encoding="utf-8")
            self.assertEqual(main([
                str(batch), "--expected-tasks-file", str(expected_path),
                "--out", str(batch / "index.jsonl"),
            ]), 2)


if __name__ == "__main__":
    unittest.main()
