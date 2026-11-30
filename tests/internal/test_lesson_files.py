#!/usr/bin/env python3
"""
Verify that all lesson JSON files load and chain together via next_lesson.
"""

import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from vimtut import Vimtut

LESSONS_DIR = Path(__file__).resolve().parent.parent.parent / "lessons"
EXPECTED_LESSON_COUNT = 32


class TestLessonFiles(unittest.TestCase):
    """All lesson files load and form valid next_lesson chains."""

    @classmethod
    def setUpClass(cls):
        cls.files = sorted(LESSONS_DIR.glob("**/*.json"))
        cls.by_file = {}
        for path in cls.files:
            with open(path, 'r') as f:
                cls.by_file[path] = json.load(f)
        cls.vimtut = Vimtut()

    def test_lesson_file_count(self):
        self.assertEqual(len(self.files), EXPECTED_LESSON_COUNT)

    def test_all_files_have_required_fields(self):
        for path, lesson in self.by_file.items():
            for key in ('id', 'title', 'instruction_text'):
                self.assertIn(key, lesson, f"{path.name} missing '{key}'")

    def test_ids_unique(self):
        ids = [lesson['id'] for lesson in self.by_file.values()]
        self.assertEqual(len(ids), len(set(ids)))

    def test_next_lesson_references_resolve(self):
        ids = {lesson['id'] for lesson in self.by_file.values()}
        for path, lesson in self.by_file.items():
            nxt = lesson.get('next_lesson')
            if nxt:
                self.assertIn(nxt, ids, f"{path.name}: unknown next_lesson '{nxt}'")

    def test_chains_cover_all_lessons(self):
        """Basic and advanced chains together include every lesson exactly once."""
        loaded = self.vimtut.basic_lessons + self.vimtut.advanced_lessons
        loaded_ids = [lesson['id'] for lesson in loaded]
        self.assertEqual(len(loaded_ids), EXPECTED_LESSON_COUNT)
        self.assertEqual(len(set(loaded_ids)), EXPECTED_LESSON_COUNT)

    def test_chain_order_follows_next_lesson(self):
        for lessons in (self.vimtut.basic_lessons, self.vimtut.advanced_lessons):
            for current, following in zip(lessons, lessons[1:]):
                self.assertEqual(
                    current.get('next_lesson'), following['id'],
                    f"{current['id']} should chain to {following['id']}",
                )
            self.assertFalse(lessons[-1].get('next_lesson') in {l['id'] for l in lessons})


if __name__ == '__main__':
    unittest.main()
