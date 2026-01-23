import numpy as np
import torch
from PIL import Image
from transformers import AutoModelForMaskGeneration, AutoProcessor

from src.structures import DetectionResult
from src.utils.mask_utils import mask_to_polygon, polygon_to_mask


class MaskSegmentor:
    def __init__(self, model_id: str = "facebook/sam-vit-base", device: str | None = None):
        """
        Initialize the mask segmentor using Segment Anything Model (SAM).

        Args:
            model_id: HuggingFace model ID for the segmentation model
            device: Device to run the model on ('cuda' or 'cpu'). If None, auto-detects.
        """
        self.model_id = model_id
        self.device = device if device else ("cuda" if torch.cuda.is_available() else "cpu")

        self.model = AutoModelForMaskGeneration.from_pretrained(model_id).to(self.device)
        self.processor = AutoProcessor.from_pretrained(model_id)

    @staticmethod
    def _extract_boxes(detection_results: list[DetectionResult]) -> list[list[list[float]]]:
        """
        Extract bounding boxes from detection results.

        Args:
            detection_results: List of DetectionResult objects

        Returns:
            List of bounding boxes in xyxy format
        """
        boxes = [result.box.xyxy for result in detection_results]
        return [boxes]

    @staticmethod
    def _refine_masks(masks: torch.BoolTensor, polygon_refinement: bool = False) -> list[np.ndarray]:
        """
        Refine raw masks from the model.

        Args:
            masks: Raw mask tensor from the model
            polygon_refinement: Whether to refine masks by converting to polygon and back

        Returns:
            List of refined binary masks as numpy arrays
        """
        masks = masks.cpu().float()
        masks = masks.permute(0, 2, 3, 1)
        # Select only the best mask (index 2) from the 3 predictions
        masks = masks[:, :, :, 2]
        masks = (masks > 0).int()
        masks = masks.numpy().astype(np.uint8)
        masks = list(masks)

        if polygon_refinement:
            for idx, mask in enumerate(masks):
                shape = mask.shape
                polygon = mask_to_polygon(mask)
                mask = polygon_to_mask(polygon, shape)
                masks[idx] = mask

        return masks

    def segment(
        self,
        img: Image.Image,
        detection_results: list[DetectionResult],
        polygon_refinement: bool = True
    ) -> list[DetectionResult]:
        """
        Generate segmentation masks for detected objects.

        Args:
            img: PIL Image to segment
            detection_results: List of DetectionResult objects with bounding boxes
            polygon_refinement: Whether to refine masks using polygon conversion

        Returns:
            List of DetectionResult objects with masks added
        """
        boxes = self._extract_boxes(detection_results)
        inputs = self.processor(images=img, input_boxes=boxes, return_tensors="pt").to(self.device)

        outputs = self.model(**inputs)
        masks = self.processor.post_process_masks(
            masks=outputs.pred_masks,
            original_sizes=inputs.original_sizes,
            reshaped_input_sizes=inputs.reshaped_input_sizes
        )[0]

        refined_masks = self._refine_masks(masks, polygon_refinement)

        for detection_result, mask in zip(detection_results, refined_masks):
            detection_result.mask = mask

        return detection_results



