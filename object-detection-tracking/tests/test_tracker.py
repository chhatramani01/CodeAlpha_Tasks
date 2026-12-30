"""Tests for the IoU tracker, using fake detections.

I can test tracking logic without a camera or the YOLO model by
feeding the tracker boxes that move a little every frame, the way a
walking person would.

Run from the object-detection-tracking folder:
    python -m unittest discover tests
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from detector import Detection  # noqa: E402
from tracker import IouTracker, iou  # noqa: E402

PERSON = 0
CAR = 2


def person_at(x, y=100):
    return Detection((x, y, x + 60, y + 160), PERSON, 0.9)


class TestIou(unittest.TestCase):
    def test_same_box_is_one(self):
        self.assertAlmostEqual(iou((0, 0, 10, 10), (0, 0, 10, 10)), 1.0)

    def test_no_overlap_is_zero(self):
        self.assertEqual(iou((0, 0, 10, 10), (20, 20, 30, 30)), 0.0)

    def test_half_overlap(self):
        # overlap 50, union 150 -> 1/3
        self.assertAlmostEqual(iou((0, 0, 10, 10), (5, 0, 15, 10)), 1 / 3, places=5)


class TestTracker(unittest.TestCase):
    def test_moving_person_keeps_same_id(self):
        tracker = IouTracker(min_hits=1)
        ids = []
        for step in range(10):
            tracks = tracker.update([person_at(50 + step * 8)])
            ids.append(tracks[0].id)
        self.assertEqual(len(set(ids)), 1)

    def test_two_people_get_different_ids(self):
        tracker = IouTracker(min_hits=1)
        tracks = tracker.update([person_at(50), person_at(400)])
        self.assertEqual(len(tracks), 2)
        self.assertNotEqual(tracks[0].id, tracks[1].id)

    def test_different_classes_do_not_match(self):
        tracker = IouTracker(min_hits=1)
        tracker.update([person_at(50)])
        # same place, but now it is a car - must be a new track
        tracks = tracker.update([Detection((50, 100, 110, 260), CAR, 0.9)])
        self.assertEqual(tracks[0].label, "car")
        self.assertEqual(tracks[0].id, 2)

    def test_track_deleted_after_max_age(self):
        tracker = IouTracker(min_hits=1, max_age=3)
        tracker.update([person_at(50)])
        for _ in range(5):
            tracker.update([])  # person left the scene
        self.assertEqual(len(tracker.tracks), 0)

    def test_unique_count(self):
        tracker = IouTracker(min_hits=2)
        for step in range(5):
            tracker.update([person_at(50 + step * 5), person_at(400)])
        self.assertEqual(tracker.unique_counts(), {"person": 2})


if __name__ == "__main__":
    unittest.main()
