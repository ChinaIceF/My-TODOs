import unittest
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from todos_parser import TODOParser


class TaskTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "todos.ini"

    def test_legacy_duplicates_and_restart(self):
        self.path.write_text("<TODO-START-MARK>任务\nA" * 2, encoding="utf8")
        store = TODOParser(self.path)
        store.set_completed([store.todos[0]], True)
        saved = TODOParser(self.path)
        today = date.today()
        self.assertEqual(len(saved.active(today.isoformat())), 2)
        self.assertEqual(saved.todos[0].day, today.isoformat())
        tomorrow = (today + timedelta(days=1)).isoformat()
        self.assertEqual(saved.active(tomorrow), [saved.todos[1]])
        self.assertEqual(saved.todos[0].text, "任务\nA")

    def test_batch_preserves_time_and_undo(self):
        store = TODOParser(self.path)
        first = store.add("A")
        second = store.add("<TODO-START-MARK>")
        first.completed_at = "2020-01-01T08:30:00"
        store.set_completed(store.todos, True)
        self.assertEqual(first.completed_at, "2020-01-01T08:30:00")
        self.assertTrue(second.completed_at)
        store.set_completed([second], False)
        saved = TODOParser(self.path)
        self.assertIsNone(saved.todos[1].completed_at)
        self.assertEqual(saved.todos[1].text, second.text)

    def test_delete_only_selected_completed_task(self):
        store = TODOParser(self.path)
        first = store.add("同名任务")
        second = store.add("同名任务")
        with self.assertRaises(ValueError):
            store.delete_completed(first)
        store.set_completed([second], True)
        with patch("todos_parser.os.replace", side_effect=PermissionError):
            with self.assertRaises(PermissionError):
                store.delete_completed(second)
        self.assertEqual(store.todos, [first, second])
        store.delete_completed(second)
        self.assertEqual(store.todos, [first])
        saved = TODOParser(self.path)
        self.assertEqual(len(saved.todos), 1)
        self.assertIsNone(saved.todos[0].completed_at)

    def test_failed_save_rolls_back(self):
        store = TODOParser(self.path)
        task = store.add("A")
        with patch("todos_parser.os.replace", side_effect=PermissionError):
            with self.assertRaises(PermissionError):
                store.set_completed([task], True)
            with self.assertRaises(PermissionError):
                store.add("B")
        self.assertEqual(store.todos, [task])
        self.assertIsNone(task.completed_at)
        self.assertIsNone(TODOParser(self.path).todos[0].completed_at)
