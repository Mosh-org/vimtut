#!/usr/bin/env python3
"""
Test that every lesson JSON file loads and chains together via next_lesson.
"""

import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from vimtut import Vimtut

LESSONS_ROOT = Path(__file__).resolve().parent.parent.parent / "lessons"


class TestLessonChain(unittest.TestCase):
    """Validate lesson JSON files and their next_lesson chains."""

    def setUp(self):
        self.vimtut = Vimtut()

    def _load_dir(self, directory):
        lessons = {}
        for path in sorted(directory.glob("*.json")):
            with open(path, 'r') as f:
                data = json.load(f)
            lessons[data['id']] = data
        return lessons

    def test_all_32_lessons_load(self):
        files = list(LESSONS_ROOT.glob("**/*.json"))
        self.assertEqual(len(files), 32)
        self.assertEqual(len(self.vimtut.lessons), 32)

    def test_required_fields(self):
        for lesson in self.vimtut.lessons:
            for key in ('id', 'setup_file', 'validation_type'):
                self.assertIn(key, lesson, f"{lesson.get('id')} missing {key}")

    def _assert_chain(self, directory, loaded):
        by_id = self._load_dir(directory)
        # Every next_lesson target must exist in the same directory set
        for lesson_id, lesson in by_id.items():
            nxt = lesson.get('next_lesson')
            if nxt:
                self.assertIn(nxt, by_id, f"{lesson_id} -> unknown {nxt}")
        # Chain covers every lesson with no orphans or cycles
        self.assertEqual([l['id'] for l in loaded], list(dict.fromkeys(l['id'] for l in loaded)))
        self.assertEqual(len(loaded), len(by_id))
        last = loaded[-1]
        self.assertFalse(last.get('next_lesson'))
        for current, following in zip(loaded, loaded[1:]):
            self.assertEqual(current.get('next_lesson'), following['id'])

    def test_basic_chain(self):
        self._assert_chain(LESSONS_ROOT, self.vimtut.basic_lessons)

    def test_advanced_chain(self):
        self._assert_chain(LESSONS_ROOT / "advanced", self.vimtut.advanced_lessons)


if __name__ == '__main__':
    unittest.main(verbosity=2)
