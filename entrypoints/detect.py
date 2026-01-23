import cv2
import numpy as np

from src.detector import ObjectDetector
from src.segmentor import MaskSegmentor

from src.visualization import plot_detections


def main():
    detector = ObjectDetector()
    segmentor = MaskSegmentor()

    input_image_path = '../data/buttons.jpeg'
    output_image_path = '../output/result.jpg'

    image = cv2.imread(input_image_path)
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)  # Convert BGR to RGB
    text = "a button."

    detections = detector.detect(image, text, threshold=0.3)



    print(f"Found {len(detections)} objects:")
    for det in detections:
        print(f"  - {det.label}: {det.score:.3f}")


    segmentor.segment(image, detections)
    plot_detections(np.array(image), detections=detections, save_name=output_image_path)
    print()



if __name__ == "__main__":
    main()