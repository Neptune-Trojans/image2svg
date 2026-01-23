from pathlib import Path


class HTMLViewer:
    """Create interactive HTML viewer for SVG detection results."""

    @staticmethod
    def create(
        svg_path: str | Path,
        output_path: str | Path,
        title: str = "Detection Results"
    ) -> None:
        """
        Create an interactive HTML viewer for the SVG.

        Args:
            svg_path: Path to the SVG file
            output_path: Path to save HTML file
            title: Title for the HTML page
        """
        # Read SVG content
        with open(svg_path, 'r') as f:
            svg_content = f.read()

        html_template = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        body {{
            margin: 0;
            padding: 20px;
            font-family: Arial, sans-serif;
            background-color: #f0f0f0;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background-color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        h1 {{
            margin-top: 0;
            color: #333;
        }}
        .controls {{
            margin-bottom: 20px;
        }}
        button {{
            padding: 10px 20px;
            margin-right: 10px;
            background-color: #4ECDC4;
            color: white;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-size: 14px;
        }}
        button:hover {{
            background-color: #45B7D1;
        }}
        .svg-container {{
            border: 1px solid #ddd;
            border-radius: 4px;
            overflow: auto;
            background-color: #fafafa;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>{title}</h1>
        <div class="controls">
            <button onclick="toggleMasks()">Toggle Masks</button>
            <button onclick="toggleBoxes()">Toggle Boxes</button>
            <button onclick="toggleLabels()">Toggle Labels</button>
            <button onclick="resetView()">Reset View</button>
        </div>
        <div class="svg-container" id="svg-container">
            {svg_content}
        </div>
    </div>

    <script>
        // Toggle functions
        function toggleMasks() {{
            const masks = document.querySelectorAll('.detection-mask');
            masks.forEach(mask => {{
                mask.style.display = mask.style.display === 'none' ? 'block' : 'none';
            }});
        }}

        function toggleBoxes() {{
            const boxes = document.querySelectorAll('.detection-box');
            boxes.forEach(box => {{
                box.style.display = box.style.display === 'none' ? 'block' : 'none';
            }});
        }}

        function toggleLabels() {{
            const labels = document.querySelectorAll('.detection-label');
            labels.forEach(label => {{
                label.style.display = label.style.display === 'none' ? 'block' : 'none';
            }});
        }}

        function resetView() {{
            location.reload();
        }}
    </script>
</body>
</html>'''

        with open(output_path, 'w') as f:
            f.write(html_template)
