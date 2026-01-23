import logging
import cv2
import numpy as np

from src.detector import ObjectDetector
from src.segmentor import MaskSegmentor
from src.visualization import plot_detections
from src.svg_converter import SVGConverter
from src.html_viewer import create_html_viewer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    logger.info("Initializing detector and segmentor...")
    detector = ObjectDetector()
    segmentor = MaskSegmentor()

    input_image_path = '../data/buttons.jpeg'
    output_image_path = '../output/result.jpg'

    logger.info(f"Loading image from: {input_image_path}")
    image = cv2.imread(input_image_path)
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)  # Convert BGR to RGB
    text = "small round fabric shirt button with holes."

    logger.info(f"Running detection with prompt: '{text}'")
    detections = detector.detect(image, text, threshold=0.30)

    logger.info(f"Found {len(detections)} objects:")
    for det in detections:
        logger.info(f"{det.label}: {det.score:.3f} at box({det.box.xmin}, {det.box.ymin}, {det.box.xmax}, {det.box.ymax})")

    logger.info("Running segmentation...")
    segmentor.segment(image, detections)

    logger.info(f"Saving annotated image to: {output_image_path}")
    plot_detections(np.array(image), detections=detections, save_name=output_image_path)

    # Export to SVG
    logger.info("Generating interactive SVG...")
    svg_path = '../output/result.svg'
    html_path = '../output/result.html'

    svg_converter = SVGConverter(image)
    svg_converter.convert(
        detections,
        output_path=svg_path,
        include_image=True,
        include_masks=True,
        include_boxes=True,
        include_labels=True
    )
    logger.info(f"SVG saved to: {svg_path}")

    # Create interactive HTML viewer
    logger.info("Creating interactive HTML viewer...")
    create_html_viewer(svg_path, html_path, title="Object Detection Results")
    logger.info(f"HTML viewer saved to: {html_path}")

    logger.info("Processing complete!")



if __name__ == "__main__":
    main()