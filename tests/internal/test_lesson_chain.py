#!/usr/bin/env python3
"""
Test that all lesson JSON files load and chain via next_lesson
"""

import json
import os
import sys
import unittest
from pathlib import Path

# Import the Vimtut class from parent directory
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from vimtut import Vimtut

LESSONS_DIR = Path(__file__).resolve().parent.parent.parent / "lessons"


class TestLessonChain(unittest.TestCase):
    """Verify lesson files are well-formed and chained."""

    def setUp(self):
        self.files = sorted(LESSONS_DIR.rglob("*.json"))
        self.lessons = {}
        for f in self.files:
            with open(f, 'r') as fh:
                data = json.load(fh)
            self.lessons[data['id']] = data

    def test_all_32_lessons_load(self):
        self.assertEqual(len(self.files), 32)
        self.assertEqual(len(self.lessons), 32, "Lesson IDs must be unique")

    def test_next_lesson_references_exist(self):
        for lesson_id, lesson in self.lessons.items():
            nxt = lesson.get('next_lesson')
            if nxt:
                self.assertIn(nxt, self.lessons, f"{lesson_id} -> unknown {nxt}")

    def test_chains_cover_all_lessons(self):
        vt = Vimtut()
        self.assertEqual(len(vt.basic_lessons), 25)
        self.assertEqual(len(vt.advanced_lessons), 7)
        chained = {l['id'] for l in vt.basic_lessons + vt.advanced_lessons}
        self.assertEqual(chained, set(self.lessons))
        # Each directory forms a single chain: walking next_lesson from the
        # first lesson visits every lesson in that directory.
        for group in (vt.basic_lessons, vt.advanced_lessons):
            ids = [l['id'] for l in group]
            for cur, nxt in zip(ids, ids[1:]):
                self.assertEqual(self.lessons[cur].get('next_lesson'), nxt)


if __name__ == '__main__':
    unittest.main(verbosity=2)
