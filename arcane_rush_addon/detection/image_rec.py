"""
Arcane Rush Image Recognition
Adapted from py-clash-bot's detection system
"""

import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Optional, Tuple, List

import cv2
import numpy as np
from PIL import Image


def load_image(path: str) -> np.ndarray:
    """Load image from file path"""
    img = Image.open(path)
    return np.array(img.convert('RGB'))


def find_image(
    screenshot: np.ndarray,
    folder: str,
    tolerance: float = 0.88,
    subcrop: Optional[Tuple[int, int, int, int]] = None,
) -> Optional[Tuple[int, int]]:
    """
    Find the first matching reference image in a screenshot

    Args:
        screenshot: Image to search through (numpy array RGB)
        folder: Folder containing reference images (within reference_images/)
        tolerance: Matching confidence threshold (0.0 to 1.0)
        subcrop: Optional region to search (x1, y1, x2, y2)

    Returns:
        (x, y) coordinates of match, or None if not found
    """
    search_image = screenshot
    offset_x, offset_y = 0, 0

    # Apply subcrop if specified
    if subcrop is not None:
        x1, y1, x2, y2 = subcrop
        search_image = screenshot[y1:y2, x1:x2]
        offset_x, offset_y = x1, y1

    # Find all reference matches
    locations, filenames = find_references(search_image, folder, tolerance)

    # Get first valid location
    coord = get_first_location(locations)
    if coord is not None:
        # Convert [y, x] to (x, y) and add offset
        return (coord[1] + offset_x, coord[0] + offset_y)

    return None


def find_references(
    image: np.ndarray,
    folder: str,
    tolerance: float = 0.88,
) -> Tuple[List[Optional[List[int]]], List[str]]:
    """
    Find all reference images from folder in the screenshot

    Args:
        image: Image to search in
        folder: Folder name within reference_images/
        tolerance: Matching confidence threshold

    Returns:
        (locations, filenames) where locations are [y, x] coords or None
    """
    # Get reference images folder
    addon_dir = Path(__file__).parent.parent
    reference_folder = addon_dir / "detection" / "reference_images" / folder

    if not reference_folder.exists():
        print(f"Warning: Reference folder not found: {reference_folder}")
        return [], []

    # Load all image files
    filenames = [
        f.name for f in reference_folder.iterdir()
        if f.suffix.lower() in ['.png', '.jpg', '.jpeg']
    ]

    if not filenames:
        print(f"Warning: No reference images found in {reference_folder}")
        return [], []

    reference_images = [
        load_image(str(reference_folder / name))
        for name in filenames
    ]

    # Parallel template matching
    with ThreadPoolExecutor(max_workers=len(reference_images)) as executor:
        futures = [
            executor.submit(compare_images, image, template, tolerance)
            for template in reference_images
        ]
        results = [future.result() for future in as_completed(futures)]

    return results, filenames


def compare_images(
    image: np.ndarray,
    template: np.ndarray,
    threshold: float = 0.8,
) -> Optional[List[int]]:
    """
    Template matching using normalized cross-correlation

    Args:
        image: Image to search in (RGB numpy array)
        template: Template to match (RGB numpy array)
        threshold: Confidence threshold (0.0 to 1.0)

    Returns:
        [y, x] coordinates of best match, or None if below threshold
    """
    # Convert to grayscale
    img_gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    template_gray = cv2.cvtColor(template, cv2.COLOR_RGB2GRAY)

    # Check if template fits in image
    if (template_gray.shape[0] > img_gray.shape[0] or
        template_gray.shape[1] > img_gray.shape[1]):
        return None

    # Perform template matching
    result = cv2.matchTemplate(img_gray, template_gray, cv2.TM_CCOEFF_NORMED)

    # Get best match
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

    # Return if confidence exceeds threshold
    if max_val >= threshold:
        return [int(max_loc[1]), int(max_loc[0])]  # [y, x]

    return None


def get_first_location(locations: List[Optional[List[int]]]) -> Optional[List[int]]:
    """Get first non-None location from list"""
    for loc in locations:
        if loc is not None:
            return loc
    return None


def pixel_is_equal(
    pix1: Tuple[int, int, int],
    pix2: Tuple[int, int, int],
    tolerance: int = 30,
) -> bool:
    """
    Check if two RGB pixels are equal within tolerance

    Args:
        pix1: First RGB pixel (r, g, b)
        pix2: Second RGB pixel (r, g, b)
        tolerance: Allowed difference per channel

    Returns:
        True if pixels match within tolerance
    """
    return all(abs(p1 - p2) <= tolerance for p1, p2 in zip(pix1, pix2))


def check_pixel_color(
    image: np.ndarray,
    coords: Tuple[int, int],
    expected_color: Tuple[int, int, int],
    tolerance: int = 30,
) -> bool:
    """
    Check if a pixel at coordinates matches expected color

    Args:
        image: Screenshot to check
        coords: (x, y) coordinates
        expected_color: Expected (r, g, b) color
        tolerance: Allowed difference per channel

    Returns:
        True if pixel matches color within tolerance
    """
    x, y = coords
    if y >= image.shape[0] or x >= image.shape[1]:
        return False

    pixel = image[y, x]  # Note: numpy uses [row, col] = [y, x]
    return pixel_is_equal(pixel, expected_color, tolerance)


def check_multiple_pixels(
    image: np.ndarray,
    coords_list: List[Tuple[int, int]],
    expected_color: Tuple[int, int, int],
    tolerance: int = 30,
) -> bool:
    """
    Check if ALL pixels in list match expected color

    Args:
        image: Screenshot to check
        coords_list: List of (x, y) coordinates
        expected_color: Expected (r, g, b) color
        tolerance: Allowed difference per channel

    Returns:
        True if ALL pixels match color within tolerance
    """
    return all(
        check_pixel_color(image, coords, expected_color, tolerance)
        for coords in coords_list
    )


def crop_image(
    image: np.ndarray,
    x1: int, y1: int, x2: int, y2: int,
) -> np.ndarray:
    """Crop image to specified region"""
    return image[y1:y2, x1:x2]


def calculate_color_distance(
    color1: Tuple[int, int, int],
    color2: Tuple[int, int, int],
) -> float:
    """
    Calculate Euclidean distance between two RGB colors

    Args:
        color1: First RGB color
        color2: Second RGB color

    Returns:
        Distance value (0 = identical, higher = more different)
    """
    return np.sqrt(sum((c1 - c2) ** 2 for c1, c2 in zip(color1, color2)))


if __name__ == "__main__":
    # Test the image recognition
    print("Arcane Rush Image Recognition Module")
    print("OpenCV version:", cv2.__version__)
