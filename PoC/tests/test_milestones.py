import importlib.util
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('milestones', HERE / 'milestones.py')
milestones = importlib.util.module_from_spec(spec)
spec.loader.exec_module(milestones)


class MilestoneTests(unittest.TestCase):
    def test_hard_cycle_and_cross_section_feedback(self):
        self.assertTrue(milestones.has_hard_cycle([('baseline-A', 'baseline-B', 'hard'), ('baseline-B', 'baseline-A', 'hard')]))
        self.assertFalse(milestones.has_hard_cycle([('baseline-A', 'answer-B', 'hard'), ('answer-B', 'later-answer-A', 'hard'), ('later-answer-A', 'baseline-A', 'feedback')]))
        self.assertTrue(milestones.has_hard_cycle([('baseline-A', 'answer-B', 'hard'), ('answer-B', 'baseline-A', 'hard')]))
        with self.assertRaises(ValueError):
            milestones.has_hard_cycle([('A', 'B', 'unknown')])
