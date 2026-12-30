"""
Simple multi-object tracker (SORT-style, written by me).

Detection alone tells me "there is a person in this frame" but not
"this is the SAME person as in the previous frame". Tracking gives
each object a stable ID so I can count unique objects and draw their
movement path.

How it works, frame by frame:
1. Predict where each known track should be now (last position plus
   its recent velocity - a very small version of what SORT does with
   a Kalman filter).
2. Match new detections to existing tracks of the same class using
   IoU (how much the boxes overlap), best matches first.
3. Unmatched detections start new tracks with a new ID.
4. Tracks that are not seen for `max_age` frames are deleted, so an
   object that leaves the scene does not stay in memory forever.

I looked at Deep SORT too, but it needs a separate appearance
(re-identification) model. For this task IoU + velocity is enough and
I can explain every line of it. The weakness is obvious: if two people
cross each other, IDs can swap. I noted that in the README.
"""


def iou(box_a, box_b):
    """Intersection over Union of two (x1, y1, x2, y2) boxes."""
    x1 = max(box_a[0], box_b[0])
    y1 = max(box_a[1], box_b[1])
    x2 = min(box_a[2], box_b[2])
    y2 = min(box_a[3], box_b[3])

    intersection = max(0, x2 - x1) * max(0, y2 - y1)
    if intersection == 0:
        return 0.0
    area_a = (box_a[2] - box_a[0]) * (box_a[3] - box_a[1])
    area_b = (box_b[2] - box_b[0]) * (box_b[3] - box_b[1])
    return intersection / (area_a + area_b - intersection)


class Track:
    def __init__(self, track_id, detection):
        self.id = track_id
        self.box = detection.box
        self.class_id = detection.class_id
        self.label = detection.label
        self.confidence = detection.confidence
        self.hits = 1               # how many frames we have seen it
        self.time_since_seen = 0    # frames since last match
        self.history = [detection.center]  # for drawing the trail
        self.velocity = (0, 0)      # centre movement per frame

    def predict_box(self):
        """Where I expect the box to be in the next frame."""
        vx, vy = self.velocity
        x1, y1, x2, y2 = self.box
        return (x1 + vx, y1 + vy, x2 + vx, y2 + vy)

    def update(self, detection):
        old_center = self.history[-1]
        new_center = detection.center
        # smooth the velocity a little so one jittery detection does
        # not throw the prediction far away
        self.velocity = (
            int(0.6 * (new_center[0] - old_center[0]) + 0.4 * self.velocity[0]),
            int(0.6 * (new_center[1] - old_center[1]) + 0.4 * self.velocity[1]),
        )
        self.box = detection.box
        self.confidence = detection.confidence
        self.hits += 1
        self.time_since_seen = 0
        self.history.append(new_center)
        if len(self.history) > 30:   # trail of last 30 points is enough
            self.history.pop(0)


class IouTracker:
    def __init__(self, max_age=30, min_hits=2, iou_threshold=0.3):
        self.max_age = max_age
        self.min_hits = min_hits
        self.iou_threshold = iou_threshold
        self.tracks = []
        self.next_id = 1
        # every ID ever created, per class - used for unique counting
        self.seen_ids = {}

    def update(self, detections):
        """Feed one frame of detections, get back the active tracks."""
        # 1) score every (track, detection) pair of the same class
        pairs = []
        for t_idx, track in enumerate(self.tracks):
            predicted = track.predict_box()
            for d_idx, det in enumerate(detections):
                if det.class_id != track.class_id:
                    continue
                score = iou(predicted, det.box)
                if score >= self.iou_threshold:
                    pairs.append((score, t_idx, d_idx))

        # 2) greedy matching: highest IoU first, each track/detection
        #    used only once. (Hungarian algorithm would be more
        #    optimal, greedy was fine in my tests.)
        pairs.sort(reverse=True)
        matched_tracks, matched_dets = set(), set()
        for score, t_idx, d_idx in pairs:
            if t_idx in matched_tracks or d_idx in matched_dets:
                continue
            self.tracks[t_idx].update(detections[d_idx])
            matched_tracks.add(t_idx)
            matched_dets.add(d_idx)

        # 3) age the tracks nobody matched, delete the old ones
        alive = []
        for t_idx, track in enumerate(self.tracks):
            if t_idx not in matched_tracks:
                track.time_since_seen += 1
            if track.time_since_seen <= self.max_age:
                alive.append(track)
        self.tracks = alive

        # 4) unmatched detections become new tracks
        for d_idx, det in enumerate(detections):
            if d_idx in matched_dets:
                continue
            track = Track(self.next_id, det)
            self.next_id += 1
            self.tracks.append(track)

        # only report tracks seen recently and confirmed by min_hits,
        # so a one-frame false detection does not get an ID on screen
        # or get counted as a unique object
        active = [
            t for t in self.tracks
            if t.time_since_seen == 0 and t.hits >= self.min_hits
        ]
        for track in active:
            self.seen_ids.setdefault(track.label, set()).add(track.id)
        return active

    def unique_counts(self):
        """How many unique objects of each class we have ever seen."""
        return {label: len(ids) for label, ids in sorted(self.seen_ids.items())}
