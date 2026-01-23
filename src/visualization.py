import cv2
import numpy as np
from matplotlib import pyplot as plt

from src.structures import DetectionResult


def annotate(image: np.ndarray, detection_results: list[DetectionResult]) -> np.ndarray:

    image_cv2 = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

    # Iterate over detections and add bounding boxes and masks
    for detection in detection_results:
        label = detection.label
        score = detection.score
        box = detection.box
        mask = detection.mask

        # Sample a random color for each detection
        color = np.random.randint(0, 256, size=3)

        # Draw bounding box
        cv2.rectangle(image_cv2, (box.xmin, box.ymin), (box.xmax, box.ymax), color.tolist(), 2)
        cv2.putText(image_cv2, f'{label}: {score:.2f}', (box.xmin, box.ymin - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color.tolist(), 2)

        # If mask is available, apply it
        if mask is not None:
            # Convert mask to uint8
            mask_uint8 = (mask * 255).astype(np.uint8)
            contours, _ = cv2.findContours(mask_uint8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            cv2.drawContours(image_cv2, contours, -1, color.tolist(), 2)

    return cv2.cvtColor(image_cv2, cv2.COLOR_BGR2RGB)

def plot_detections(image: np.ndarray, detections: list[DetectionResult], save_name: str | None = None) -> None:
    annotated_image = annotate(image, detections)

    if save_name:
        # Save directly without creating a plot window
        plt.figure()
        plt.imshow(annotated_image)
        plt.axis('off')
        plt.savefig(save_name, bbox_inches='tight', pad_inches=0)
        plt.close()
    else:
        # Display the plot
        plt.figure()
        plt.imshow(annotated_image)
        plt.axis('off')
        plt.show()