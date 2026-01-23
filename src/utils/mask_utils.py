import cv2
import numpy as np


def mask_to_polygon(mask: np.ndarray) -> list[list[int]]:
    """
    Convert a binary mask to a polygon by finding the largest contour.

    Args:
        mask: Binary mask as numpy array

    Returns:
        List of [x, y] coordinates representing the polygon vertices
    """
    # Find contours in the binary mask
    contours, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Find the contour with the largest area
    largest_contour = max(contours, key=cv2.contourArea)

    # Extract the vertices of the contour
    polygon = largest_contour.reshape(-1, 2).tolist()

    return polygon


def polygon_to_mask(polygon: list[tuple[int, int]], image_shape: tuple[int, int]) -> np.ndarray:
    """
    Convert a polygon to a segmentation mask.

    Args:
        polygon: List of (x, y) coordinates representing the vertices of the polygon
        image_shape: Shape of the image (height, width) for the mask

    Returns:
        Segmentation mask with the polygon filled
    """
    # Create an empty mask
    mask = np.zeros(image_shape, dtype=np.uint8)

    # Convert polygon to an array of points
    pts = np.array(polygon, dtype=np.int32)

    # Fill the polygon with white color (255)
    cv2.fillPoly(mask, [pts], color=(255,))

    return mask