import base64
from io import BytesIO
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from src.structures import DetectionResult
from src.utils.mask_utils import mask_to_polygon


class SVGConverter:
    """Convert detection results to interactive SVG format."""

    def __init__(self, image: np.ndarray):
        """
        Initialize the SVG converter.

        Args:
            image: Input image as numpy array (RGB format)
        """
        self.image = image
        self.height, self.width = image.shape[:2]

    def _image_to_base64(self) -> str:
        """Convert image to base64 string for embedding in SVG."""
        pil_image = Image.fromarray(self.image)
        buffer = BytesIO()
        pil_image.save(buffer, format='PNG')
        img_str = base64.b64encode(buffer.getvalue()).decode()
        return f"data:image/png;base64,{img_str}"

    def _generate_color(self, index: int) -> str:
        """Generate a unique color for each detection."""
        colors = [
            "#FF6B6B", "#4ECDC4", "#45B7D1", "#FFA07A", "#98D8C8",
            "#F7DC6F", "#BB8FCE", "#85C1E2", "#F8B739", "#52B788"
        ]
        return colors[index % len(colors)]

    def _mask_to_svg_path(self, mask: np.ndarray) -> str:
        """Convert mask to SVG path data."""
        polygon = mask_to_polygon(mask)
        if not polygon:
            return ""

        # Start path
        path_data = f"M {polygon[0][0]},{polygon[0][1]}"

        # Add remaining points
        for point in polygon[1:]:
            path_data += f" L {point[0]},{point[1]}"

        # Close path
        path_data += " Z"

        return path_data

    def convert(
        self,
        detections: list[DetectionResult],
        output_path: str | Path,
        include_image: bool = True,
        include_masks: bool = True,
        include_boxes: bool = True,
        include_labels: bool = True
    ) -> None:
        """
        Convert detections to interactive SVG file.

        Args:
            detections: List of detection results
            output_path: Path to save SVG file
            include_image: Whether to embed the original image
            include_masks: Whether to include segmentation masks
            include_boxes: Whether to include bounding boxes
            include_labels: Whether to include text labels
        """
        svg_parts = []

        # SVG header
        svg_parts.append(f'''<svg width="{self.width}" height="{self.height}"
            xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">''')

        # Add CSS for interactivity
        svg_parts.append(self._generate_css())

        # Embed image as background
        if include_image:
            img_data = self._image_to_base64()
            svg_parts.append(f'''<image href="{img_data}" width="{self.width}" height="{self.height}"/>''')

        # Add detections
        for idx, detection in enumerate(detections):
            color = self._generate_color(idx)
            group_id = f"detection-{idx}"

            svg_parts.append(f'<g id="{group_id}" class="detection-group">')

            # Add invisible clickable area (full bounding box)
            box = detection.box
            svg_parts.append(f'''<rect x="{box.xmin}" y="{box.ymin}"
                width="{box.xmax - box.xmin}" height="{box.ymax - box.ymin}"
                fill="transparent" stroke="none"
                class="detection-clickable-area"/>''')

            # Add mask
            if include_masks and detection.mask is not None:
                path_data = self._mask_to_svg_path(detection.mask)
                if path_data:
                    svg_parts.append(f'''<path d="{path_data}"
                        fill="{color}" fill-opacity="0.3"
                        stroke="{color}" stroke-width="2"
                        class="detection-mask" pointer-events="none"/>''')

            # Add bounding box
            if include_boxes:
                box = detection.box
                svg_parts.append(f'''<rect x="{box.xmin}" y="{box.ymin}"
                    width="{box.xmax - box.xmin}" height="{box.ymax - box.ymin}"
                    fill="none" stroke="{color}" stroke-width="3"
                    class="detection-box" pointer-events="none"/>''')

            # Add ID badge (small circle with number at top-left of box)
            badge_x = detection.box.xmin - 12
            badge_y = detection.box.ymin - 12
            svg_parts.append(f'''<circle cx="{detection.box.xmin}" cy="{detection.box.ymin}"
                r="12" fill="{color}" class="detection-id-badge" pointer-events="none"/>''')
            svg_parts.append(f'''<text x="{detection.box.xmin}" y="{detection.box.ymin}"
                fill="white" font-size="12" font-weight="bold" text-anchor="middle"
                dominant-baseline="middle" class="detection-id-text" pointer-events="none">{idx}</text>''')

            # Store label and score in data attributes for tooltip
            svg_parts.append(f'<title>ID: {idx} | {detection.label} | Score: {detection.score:.3f}</title>')

            svg_parts.append('</g>')

        # Close SVG
        svg_parts.append('</svg>')

        # Write to file
        with open(output_path, 'w') as f:
            f.write('\n'.join(svg_parts))

    def _generate_css(self) -> str:
        """Generate CSS for interactive SVG."""
        return '''
        <style>
            .detection-group {
                cursor: pointer;
                transition: opacity 0.3s;
            }
            .detection-group:hover {
                opacity: 0.8;
            }
            .detection-mask {
                transition: fill-opacity 0.3s;
            }
            .detection-group:hover .detection-mask {
                fill-opacity: 0.5;
            }
            .detection-box {
                transition: stroke-width 0.3s;
            }
            .detection-group:hover .detection-box {
                stroke-width: 5;
            }
            .detection-label {
                font-family: Arial, sans-serif;
                text-shadow: 1px 1px 2px rgba(0,0,0,0.8);
            }
        </style>
        '''



