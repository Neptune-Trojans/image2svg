# Image to SVG Object Detection

Detect objects in images and convert them to interactive SVG files with clickable overlays.

## What it does

This tool finds objects in images using text descriptions (like "button" or "person"), then creates an SVG file with bounding boxes and masks. You get an HTML file where you can click on detected objects to see details.

## Features

- Find objects using text descriptions
- Generate SVG files with masks and bounding boxes
- Interactive HTML viewer with clickable detections
- Toggle visibility of boxes and masks
- View detection scores and positions

## Installation

```bash
pip install -r requirements.txt
```

## Usage

Run the example:

```bash
cd entrypoints
python detect.py
```

The script will:
1. Load an image from `data/`
2. Detect objects based on a text prompt
3. Generate `output/result.svg` and `output/result.html`
4. Open the HTML file in a browser to interact with detections

## Project Structure

```
image2svg/
├── src/
│   ├── detector.py          # Object detection
│   ├── segmentor.py         # Segmentation masks
│   ├── svg_converter.py     # SVG generation
│   ├── html_viewer.py       # HTML viewer
│   └── visualization.py     # Plotting
├── entrypoints/
│   └── detect.py           # Main script
├── data/                   # Input images
└── output/                 # Results
```

## How the HTML Viewer Works

Open the generated HTML file in a browser:
- Click on any detected object to see its details
- Use toggle buttons to show/hide masks and boxes
- Tooltip shows: ID, label, confidence score, position, and size

## Output Files

- `result.svg` - Vector graphics with embedded image, boxes, and masks
- `result.html` - Interactive viewer with clickable detections
- `result.jpg` - Annotated image with overlays

