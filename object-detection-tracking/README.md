# 🎯 Object Detection and Tracking with YOLOv8

**CodeAlpha Artificial Intelligence Internship · Task 4 (Object Detection and Tracking)**
**By Chhatramani Yadav**

## What I built

![Object detection demo](screenshots/demo_detection.svg)

*Demo 1 — detection on a sample photo: 4 people and 1 bus detected with confidence scores.*

![Object tracking demo](screenshots/demo_tracking.svg)

*Demo 2 — tracking in a video: each object keeps a stable ID (ID 1, ID 2, …) with a movement trail, and live counts are shown at the bottom.*

This project detects objects in a webcam feed, a video file, or a single image, draws bounding boxes with labels, and **tracks each object across frames with a stable ID** (ID 1 person, ID 2 person, ID 3 bus…), including a movement trail behind each object. At the end it prints how many *unique* objects of each class it saw, and it can save the annotated video and a CSV log of every detection.

```bash
python download_model.py                       # one time, ~13 MB
python main.py --source 0                      # webcam, press q to quit
python main.py --source street.mp4 --save outputs/street_tracked.mp4
python main.py --source photo.jpg --save outputs/photo_detected.jpg
python main.py --source 0 --classes person,car --log outputs/log.csv
```

## How it works

The pipeline has three parts, each in its own file:

### 1. Detection — `detector.py`

I used the pretrained **YOLOv8n** model (nano version, trained on the COCO dataset, 80 classes like person, car, bus, dog, chair) in **ONNX** format, running on CPU with ONNX Runtime and OpenCV.

I chose ONNX instead of installing the full `ultralytics` + PyTorch package for two reasons: PyTorch is a very large download and I don't have a strong GPU, and writing the processing myself taught me what YOLO actually does. With the high-level library everything hides behind one `.predict()` call. Here I had to implement:

- **Letterboxing** — resizing the frame to 640×640 without stretching it (padding with grey), and remembering the scale/padding so boxes can be mapped back to the original image coordinates.
- **Decoding the output** — the model returns 8,400 candidate boxes, each with centre, width, height and 80 class scores. I keep the best class per box and drop anything below the confidence threshold (default 0.35).
- **Non-maximum suppression (NMS)** — the model proposes many overlapping boxes for the same person; NMS keeps only the best one.

One performance detail I am happy with: my first version looped over all 8,400 candidates in Python. Filtering them with NumPy first (most candidates are background with tiny scores) made inference measurably faster.

### 2. Tracking — `tracker.py`

Detection alone cannot tell me if the person in this frame is the *same* person as in the last frame. So I wrote a small **SORT-style tracker** myself:

1. Predict where each known track should be now (last position + recent velocity).
2. Match new detections to existing tracks of the same class using **IoU** (intersection over union — how much the boxes overlap), best matches first.
3. Unmatched detections start new tracks with a new ID.
4. Tracks not seen for 30 frames are deleted, so objects that leave the scene don't stay in memory forever.
5. A track must be seen in at least 2 frames before it is shown/counted, so a one-frame false detection doesn't become a "unique object".

I read about Deep SORT as well, but it needs a separate appearance (re-identification) model. For this task IoU + velocity is enough and I can explain every line. The known weakness: if two people cross each other, their IDs can swap, because the tracker only looks at box overlap, not appearance.

### 3. Main program — `main.py`

Handles the three input types (webcam / video / image), draws boxes, ID labels and trails, shows live per-class counts, saves annotated output, and writes the optional CSV log (`frame, track_id, class, confidence, x1, y1, x2, y2`).

The model file is **not committed to GitHub** (13 MB binary). `download_model.py` fetches it from the official Ultralytics GitHub release and verifies its SHA-256 hash, so I know the download is complete and unchanged.

## Project structure

```
object-detection-tracking/
├── main.py              # CLI: webcam / video / image, drawing, saving, CSV log
├── detector.py          # YOLOv8n ONNX inference, letterbox, NMS
├── tracker.py           # my SORT-style IoU tracker
├── download_model.py    # downloads + hash-verifies the model
├── tests/
│   └── test_tracker.py  # tracker unit tests with fake detections
└── requirements.txt
```

## How to run

```bash
git clone https://github.com/chhatramani01/CodeAlpha_Tasks.git
cd CodeAlpha_Tasks/object-detection-tracking

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

python download_model.py        # downloads models/yolov8n.onnx (~13 MB)
python main.py --source 0       # webcam
```

> Note: if you run this on a headless server (no display), add `--no-display` and use `--save` to write the annotated video/image to a file.

## How I tested it

**Sample image:** I ran the detector on the standard Ultralytics sample photo (people standing in front of a bus, 810×1080). Result:

```
Detected 5 object(s):
  person   confidence 0.89
  person   confidence 0.88
  person   confidence 0.88
  bus      confidence 0.84
  person   confidence 0.44
```

That is 4 people and 1 bus, which matches the photo.

**Video tracking:** I made a 60-frame test video by slowly panning a crop window across that photo, so the people and bus move through the frame like a camera pan. The tracker kept stable IDs for the whole clip and reported exactly:

```
Processed 60 frames
Unique objects tracked:
  bus: 1
  person: 4
```

No duplicate IDs were created for the same person, which is the main thing tracking is supposed to guarantee.

**Speed:** on CPU (no GPU) inference averaged about **134 ms per frame (~7 FPS)** for detection on that image, and about **5 FPS** for the full detection + tracking pipeline on the test video. That is usable but not smooth 30 FPS video. A GPU, a smaller input size (for example 416), or processing every second frame would make it real-time — the nano model was already my choice for speed over accuracy.

**Unit tests:** the tracker logic is tested with fake moving boxes (no camera or model needed) — same ID for a moving person, different IDs for two people, no matching across classes, track deletion after `max_age`, and unique counting:

```bash
python -m unittest discover tests
# Ran 8 tests ... OK
```

## Limitations and what I would improve next

- **ID swaps on crossing:** when two people cross paths, IoU matching can swap their IDs. Deep SORT's appearance model fixes this, at the cost of a second model.
- **CPU speed:** ~5–7 FPS on CPU is fine for counting and logging, but not for smooth live video. I would add a frame-skip option and try the 416×416 input size.
- **COCO classes only:** the model knows 80 everyday classes. It cannot detect Nepal-specific things (for example a *tempo* or *microbus* would probably be labelled bus/truck). Fine-tuning YOLOv8 on a small custom dataset is the natural next step.
- **Occlusion:** if a person goes fully behind a bus for more than 30 frames, they get a new ID when they reappear.

## What I learned

The most interesting part was that "using YOLO" is only half the project. The model file does the neural network work, but letterboxing, coordinate mapping, NMS, and especially tracking are where the real engineering is — and where most of my bugs were (boxes in the wrong place until I undid the letterbox padding correctly, duplicate IDs until I added the `min_hits` confirmation). Writing the tracker myself, instead of importing one, is what made the SORT paper's idea actually click for me.
