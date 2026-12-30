"""
Object detection + tracking - main program.

CodeAlpha AI internship - Task 4
Chhatramani Yadav

Examples:
    # webcam (press q to quit)
    python main.py --source 0

    # a video file, save the annotated output
    python main.py --source street.mp4 --save outputs/street_tracked.mp4

    # a single image (detection only, nothing to track)
    python main.py --source photo.jpg --save outputs/photo_detected.jpg

    # only track people and cars, and log every detection to CSV
    python main.py --source 0 --classes person,car --log outputs/log.csv

First time only, download the model:
    python download_model.py
"""

import argparse
import csv
import sys
import time
from collections import Counter
from pathlib import Path

import cv2

from detector import COCO_CLASSES, YoloDetector
from tracker import IouTracker

BASE_DIR = Path(__file__).parent
DEFAULT_MODEL = BASE_DIR / "models" / "yolov8n.onnx"

# a few BGR colours, cycled by track ID so each object keeps its colour
COLOURS = [
    (56, 56, 255), (151, 157, 255), (31, 112, 255), (29, 178, 255),
    (49, 210, 207), (10, 249, 72), (23, 204, 146), (134, 219, 61),
    (52, 147, 26), (187, 212, 0), (168, 153, 44), (255, 194, 0),
    (147, 69, 52), (255, 115, 100), (236, 24, 0), (255, 56, 132),
    (133, 0, 82), (255, 56, 203), (200, 149, 255), (199, 55, 255),
]


def colour_for(track_id):
    return COLOURS[track_id % len(COLOURS)]


def draw_track(frame, track):
    colour = colour_for(track.id)
    x1, y1, x2, y2 = track.box
    cv2.rectangle(frame, (x1, y1), (x2, y2), colour, 2)

    label = f"ID {track.id} {track.label} {track.confidence:.2f}"
    (text_w, text_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 2)
    cv2.rectangle(frame, (x1, y1 - text_h - 8), (x1 + text_w + 6, y1), colour, -1)
    cv2.putText(frame, label, (x1 + 3, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)

    # movement trail
    for i in range(1, len(track.history)):
        cv2.line(frame, track.history[i - 1], track.history[i], colour, 2)


def draw_detection(frame, det):
    x1, y1, x2, y2 = det.box
    cv2.rectangle(frame, (x1, y1), (x2, y2), (56, 56, 255), 2)
    label = f"{det.label} {det.confidence:.2f}"
    # filled label background, plain red text was hard to read on
    # busy photos (noticed in my demo screenshot)
    (text_w, text_h), _ = cv2.getTextSize(
        label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
    label_y = max(text_h + 8, y1)
    cv2.rectangle(frame, (x1, label_y - text_h - 8),
                  (x1 + text_w + 6, label_y), (56, 56, 255), -1)
    cv2.putText(frame, label, (x1 + 3, label_y - 5),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)


def parse_args():
    parser = argparse.ArgumentParser(
        description="YOLOv8 object detection with IoU tracking")
    parser.add_argument("--source", default="0",
                        help="0 for webcam, or path to a video/image file")
    parser.add_argument("--model", default=str(DEFAULT_MODEL),
                        help="path to yolov8n.onnx")
    parser.add_argument("--conf", type=float, default=0.35,
                        help="confidence threshold (default 0.35)")
    parser.add_argument("--classes", default="",
                        help="comma separated classes to keep, e.g. person,car")
    parser.add_argument("--save", default="",
                        help="save annotated output to this path")
    parser.add_argument("--log", default="",
                        help="write per-frame detections to this CSV file")
    parser.add_argument("--no-display", action="store_true",
                        help="do not open a window (useful on a server)")
    return parser.parse_args()


def main():
    args = parse_args()

    if not Path(args.model).exists():
        print(f"Model not found: {args.model}")
        print("Download it first:  python download_model.py")
        sys.exit(1)

    wanted = None
    if args.classes:
        wanted = {c.strip() for c in args.classes.split(",") if c.strip()}
        unknown = wanted - set(COCO_CLASSES)
        if unknown:
            print(f"Unknown class name(s): {', '.join(sorted(unknown))}")
            print("Valid classes are the 80 COCO names, e.g. person, car, bus, dog")
            sys.exit(1)

    detector = YoloDetector(args.model, conf_threshold=args.conf)
    tracker = IouTracker()

    # ---------- single image ----------
    source_path = Path(args.source)
    if source_path.suffix.lower() in (".jpg", ".jpeg", ".png", ".bmp", ".webp"):
        image = cv2.imread(str(source_path))
        if image is None:
            print(f"Could not read image: {args.source}")
            sys.exit(1)
        start = time.time()
        detections = detector.detect(image)
        if wanted:
            detections = [d for d in detections if d.label in wanted]
        elapsed_ms = (time.time() - start) * 1000

        print(f"Detected {len(detections)} object(s) in {elapsed_ms:.0f} ms:")
        for det in detections:
            print(f"  {det.label:15s} confidence {det.confidence:.2f}  box {det.box}")
            draw_detection(image, det)

        if args.save:
            Path(args.save).parent.mkdir(parents=True, exist_ok=True)
            cv2.imwrite(args.save, image)
            print(f"Saved annotated image to {args.save}")
        if not args.no_display:
            cv2.imshow("Detection - press any key to close", image)
            cv2.waitKey(0)
            cv2.destroyAllWindows()
        return

    # ---------- webcam or video ----------
    capture_source = int(args.source) if args.source.isdigit() else args.source
    cap = cv2.VideoCapture(capture_source)
    if not cap.isOpened():
        print(f"Could not open source: {args.source}")
        print("If this is a webcam, check that no other app is using it.")
        sys.exit(1)

    fps_in = cap.get(cv2.CAP_PROP_FPS) or 30
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    writer = None
    if args.save:
        Path(args.save).parent.mkdir(parents=True, exist_ok=True)
        writer = cv2.VideoWriter(
            args.save, cv2.VideoWriter_fourcc(*"mp4v"), fps_in, (width, height))

    log_file = log_writer = None
    if args.log:
        Path(args.log).parent.mkdir(parents=True, exist_ok=True)
        log_file = open(args.log, "w", newline="", encoding="utf-8")
        log_writer = csv.writer(log_file)
        log_writer.writerow(
            ["frame", "track_id", "class", "confidence", "x1", "y1", "x2", "y2"])

    print("Running... press 'q' in the video window to stop.")
    frame_no = 0
    total_time = 0.0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            frame_no += 1

            start = time.time()
            detections = detector.detect(frame)
            if wanted:
                detections = [d for d in detections if d.label in wanted]
            tracks = tracker.update(detections)
            total_time += time.time() - start

            for track in tracks:
                draw_track(frame, track)
                if log_writer:
                    log_writer.writerow([
                        frame_no, track.id, track.label,
                        f"{track.confidence:.3f}", *track.box])

            counts = Counter(t.label for t in tracks)
            summary = ", ".join(f"{k}: {v}" for k, v in sorted(counts.items()))
            # summary at the bottom so it does not cover track labels
            # at the top of the frame
            cv2.rectangle(frame, (0, height - 38), (width, height),
                          (0, 0, 0), -1)
            cv2.putText(frame, f"Frame {frame_no}  {summary}",
                        (10, height - 12),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

            if writer:
                writer.write(frame)
            if not args.no_display:
                cv2.imshow("Object Detection + Tracking - q to quit", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
    finally:
        cap.release()
        if writer:
            writer.release()
        if log_file:
            log_file.close()
        if not args.no_display:
            cv2.destroyAllWindows()

    if frame_no:
        print(f"\nProcessed {frame_no} frames, "
              f"average {frame_no / total_time:.1f} FPS for detection+tracking")
    print("Unique objects tracked:")
    for label, count in tracker.unique_counts().items():
        print(f"  {label}: {count}")
    if args.save:
        print(f"Saved annotated video to {args.save}")
    if args.log:
        print(f"Detection log written to {args.log}")


if __name__ == "__main__":
    main()
