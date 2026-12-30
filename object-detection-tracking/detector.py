"""
YOLOv8 object detector using ONNX Runtime.

CodeAlpha AI internship - Task 4 (Object Detection and Tracking)
Chhatramani Yadav

I used the pretrained YOLOv8n model (the nano version, trained on the
COCO dataset with 80 classes) exported to ONNX. Why ONNX instead of
installing the full ultralytics + PyTorch package? PyTorch is a very
big download and my laptop does not have a strong GPU. ONNX Runtime
runs the same model on CPU with a much smaller install, and writing
the pre/post-processing myself taught me what YOLO actually outputs
instead of hiding everything behind one .predict() call.

Model file is not committed to GitHub (13 MB binary). Download it with:
    python download_model.py
"""

import cv2
import numpy as np
import onnxruntime as ort

# The 80 COCO classes YOLOv8 was trained on, in the model's order.
COCO_CLASSES = [
    "person", "bicycle", "car", "motorcycle", "airplane", "bus", "train",
    "truck", "boat", "traffic light", "fire hydrant", "stop sign",
    "parking meter", "bench", "bird", "cat", "dog", "horse", "sheep",
    "cow", "elephant", "bear", "zebra", "giraffe", "backpack", "umbrella",
    "handbag", "tie", "suitcase", "frisbee", "skis", "snowboard",
    "sports ball", "kite", "baseball bat", "baseball glove", "skateboard",
    "surfboard", "tennis racket", "bottle", "wine glass", "cup", "fork",
    "knife", "spoon", "bowl", "banana", "apple", "sandwich", "orange",
    "broccoli", "carrot", "hot dog", "pizza", "donut", "cake", "chair",
    "couch", "potted plant", "bed", "dining table", "toilet", "tv",
    "laptop", "mouse", "remote", "keyboard", "cell phone", "microwave",
    "oven", "toaster", "sink", "refrigerator", "book", "clock", "vase",
    "scissors", "teddy bear", "hair drier", "toothbrush",
]

INPUT_SIZE = 640  # YOLOv8n ONNX model expects 640x640 input


class Detection:
    """One detected object: box in (x1, y1, x2, y2) pixel coordinates."""

    def __init__(self, box, class_id, confidence):
        self.box = box                # tuple of 4 ints
        self.class_id = class_id
        self.confidence = confidence

    @property
    def label(self):
        return COCO_CLASSES[self.class_id]

    @property
    def center(self):
        x1, y1, x2, y2 = self.box
        return ((x1 + x2) // 2, (y1 + y2) // 2)

    def __repr__(self):
        return f"Detection({self.label}, {self.confidence:.2f}, {self.box})"


def letterbox(image, size=INPUT_SIZE):
    """Resize image into a square without stretching it.

    YOLO wants 640x640. If I simply resize a 810x1080 photo to
    640x640, people look stretched and detection quality drops.
    Letterboxing scales the image to fit and pads the empty space
    with grey (114), same as the official YOLO preprocessing.

    Returns the padded image, the scale used, and the x/y padding,
    which I need later to map boxes back to original coordinates.
    """
    h, w = image.shape[:2]
    scale = min(size / w, size / h)
    new_w, new_h = int(round(w * scale)), int(round(h * scale))
    resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_LINEAR)

    pad_x = (size - new_w) // 2
    pad_y = (size - new_h) // 2
    padded = np.full((size, size, 3), 114, dtype=np.uint8)
    padded[pad_y:pad_y + new_h, pad_x:pad_x + new_w] = resized
    return padded, scale, pad_x, pad_y


class YoloDetector:
    def __init__(self, model_path, conf_threshold=0.35, iou_threshold=0.45):
        self.conf_threshold = conf_threshold
        self.iou_threshold = iou_threshold
        self.session = ort.InferenceSession(
            str(model_path), providers=["CPUExecutionProvider"]
        )
        self.input_name = self.session.get_inputs()[0].name

    def detect(self, image):
        """Run detection on one BGR image (as OpenCV reads it)."""
        padded, scale, pad_x, pad_y = letterbox(image)

        # BGR -> RGB, HWC -> CHW, 0-255 -> 0.0-1.0, add batch dim
        blob = cv2.cvtColor(padded, cv2.COLOR_BGR2RGB)
        blob = blob.transpose(2, 0, 1).astype(np.float32) / 255.0
        blob = np.expand_dims(blob, axis=0)

        output = self.session.run(None, {self.input_name: blob})[0]
        # YOLOv8 output shape: (1, 84, 8400)
        # 84 = 4 box values (cx, cy, w, h) + 80 class scores
        # 8400 = candidate boxes the model proposes
        predictions = output[0].T  # now (8400, 84)

        boxes, confidences, class_ids = [], [], []
        img_h, img_w = image.shape[:2]

        # Most of the 8400 candidates are background with tiny scores.
        # Filtering them with numpy first (instead of a Python loop
        # over all 8400) made this noticeably faster on CPU.
        class_scores = predictions[:, 4:]
        best_class = np.argmax(class_scores, axis=1)
        best_score = class_scores[np.arange(len(predictions)), best_class]
        candidate_idx = np.where(best_score >= self.conf_threshold)[0]

        for idx in candidate_idx:
            row = predictions[idx]
            class_id = int(best_class[idx])
            confidence = float(best_score[idx])

            cx, cy, w, h = row[:4]
            # convert centre format to corners, and undo letterbox
            x1 = (cx - w / 2 - pad_x) / scale
            y1 = (cy - h / 2 - pad_y) / scale
            x2 = (cx + w / 2 - pad_x) / scale
            y2 = (cy + h / 2 - pad_y) / scale

            # keep the box inside the image
            x1 = max(0, min(int(x1), img_w - 1))
            y1 = max(0, min(int(y1), img_h - 1))
            x2 = max(0, min(int(x2), img_w - 1))
            y2 = max(0, min(int(y2), img_h - 1))
            if x2 <= x1 or y2 <= y1:
                continue

            boxes.append([x1, y1, x2 - x1, y2 - y1])  # NMS wants x,y,w,h
            confidences.append(confidence)
            class_ids.append(class_id)

        if not boxes:
            return []

        # Non-maximum suppression: the model proposes many overlapping
        # boxes for the same object, NMS keeps only the best one.
        keep = cv2.dnn.NMSBoxes(
            boxes, confidences, self.conf_threshold, self.iou_threshold
        )
        detections = []
        for i in np.array(keep).flatten():
            x, y, w, h = boxes[i]
            detections.append(
                Detection((x, y, x + w, y + h), class_ids[i], confidences[i])
            )
        # most confident first, looks nicer in logs
        detections.sort(key=lambda d: d.confidence, reverse=True)
        return detections
