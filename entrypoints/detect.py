import numpy as np
from PIL import Image

from src.detector import ObjectDetector
from src.visualization import plot_detections


def main():
    detector = ObjectDetector()

    input_image_path = '../data/buttons.jpeg'
    output_image_path = '../output/result.jpg'

    image = Image.open(input_image_path)
    text = "a button."

    detections = detector.detect(image, text, threshold=0.3)

    plot_detections(np.array(image), detections=detections, save_name=output_image_path)

    print(f"Found {len(detections)} objects:")
    for det in detections:
        print(f"  - {det.label}: {det.score:.3f}")


if __name__ == "__main__":
    main()