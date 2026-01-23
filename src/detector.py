import torch
from PIL import Image
from transformers import AutoProcessor, AutoModelForZeroShotObjectDetection

from src.structures import DetectionResult, BoundingBox
from src.visualization import plot_detections


class ObjectDetector:
    def __init__(self, model_id: str = "IDEA-Research/grounding-dino-tiny", device: str | None = None):
        """
        Initialize the object detector.

        Args:
            model_id: HuggingFace model ID for the detection model
            device: Device to run the model on ('cuda' or 'cpu'). If None, auto-detects.
        """
        self.model_id = model_id
        self.device = device if device else ("cuda" if torch.cuda.is_available() else "cpu")

        self.processor = AutoProcessor.from_pretrained(model_id)
        self.model = AutoModelForZeroShotObjectDetection.from_pretrained(model_id).to(self.device)

    @staticmethod
    def _convert_to_detection_results(raw_results: dict) -> list[DetectionResult]:
        """
        Convert raw model results to DetectionResult objects.

        Args:
            raw_results: Raw results from post_process_grounded_object_detection

        Returns:
            List of DetectionResult objects
        """
        boxes = raw_results['boxes']
        scores = raw_results['scores']
        labels = raw_results['labels']

        return [
            DetectionResult(
                score=float(score),
                label=label,
                box=BoundingBox(
                    xmin=int(box[0]),
                    ymin=int(box[1]),
                    xmax=int(box[2]),
                    ymax=int(box[3])
                )
            )
            for box, score, label in zip(boxes, scores, labels)
        ]

    def detect(self, img: Image.Image, text_prompt: str, threshold: float = 0.3) -> list[DetectionResult]:
        """
        Detect objects in an image based on text prompt.

        Args:
            img: PIL Image to detect objects in
            text_prompt: Text description of objects to detect (lowercase, end with dot)
            threshold: Confidence threshold for detections

        Returns:
            List of DetectionResult objects
        """
        inputs = self.processor(images=img, text=text_prompt, return_tensors="pt").to(self.device)

        with torch.no_grad():
            outputs = self.model(**inputs)

        results = self.processor.post_process_grounded_object_detection(
            outputs,
            inputs.input_ids,
            threshold=threshold,
            target_sizes=[img.size[::-1]]
        )

        return self._convert_to_detection_results(results[0])