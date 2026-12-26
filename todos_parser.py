import json
import os
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile


@dataclass(eq=False)
class Task:
    text: str
    completed_at: str = None

    @property
    def day(self):
        return self.completed_at[:10] if self.completed_at else None


class TODOParser:
    def __init__(self, path):
        self.path = Path(path)
        raw = self.path.read_text(encoding="utf-8-sig") if self.path.exists() else ""
        if not raw.strip() or raw.lstrip().startswith("<TODO-START-MARK>"):
            self.todos = [Task(text) for text in raw.split("<TODO-START-MARK>")[1:]]
        else:
            self.todos = [Task(**item) for item in json.loads(raw)]

    def active(self, day):
        return [task for task in self.todos if task.day in (None, day)]

    def write(self):
        # Replace only after the entire snapshot has been written successfully.
        temp = NamedTemporaryFile("w", encoding="utf-8", dir=self.path.parent, delete=False)
        try:
            with temp:
                json.dump([asdict(task) for task in self.todos], temp,
                          ensure_ascii=False, indent=2)
            os.replace(temp.name, self.path)
        except OSError:
            Path(temp.name).unlink(missing_ok=True)
            raise

    def add(self, text):
        task = Task(text)
        self.todos.append(task)
        try:
            self.write()
        except OSError:
            self.todos.pop()
            raise
        return task

    def delete_completed(self, task):
        if not task.completed_at:
            raise ValueError("只能删除已完成的任务")
        index = self.todos.index(task)
        self.todos.pop(index)
        try:
            self.write()
        except OSError:
            self.todos.insert(index, task)
            raise

    def set_completed(self, tasks, checked):
        previous = [(task, task.completed_at) for task in tasks
                    if bool(task.completed_at) != checked]
        if not previous:
            return
        stamp = datetime.now().isoformat(timespec="seconds") if checked else None
        for task, _ in previous:
            task.completed_at = stamp
        try:
            self.write()
        except OSError:
            for task, stamp in previous:
                task.completed_at = stamp
            raise
