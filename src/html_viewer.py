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
            position: relative;
        }}
        .tooltip {{
            position: absolute;
            background-color: rgba(0, 0, 0, 0.9);
            color: white;
            padding: 12px 16px;
            border-radius: 6px;
            font-size: 14px;
            pointer-events: none;
            z-index: 1000;
            display: none;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3);
            max-width: 250px;
        }}
        .tooltip.visible {{
            display: block;
        }}
        .tooltip-row {{
            margin: 4px 0;
        }}
        .tooltip-label {{
            font-weight: bold;
            color: #4ECDC4;
        }}
        .detection-mask {{
            cursor: pointer;
        }}
        .detection-group.active {{
            opacity: 1 !important;
        }}
        .detection-group.active .detection-box {{
            stroke-width: 5 !important;
            filter: drop-shadow(0 0 6px currentColor);
        }}
        .detection-group.active .detection-mask {{
            fill-opacity: 0.6 !important;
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
            <div class="tooltip" id="tooltip"></div>
        </div>
    </div>

    <script>
        let activeDetection = null;
        const tooltip = document.getElementById('tooltip');

        // Initialize detection click handlers
        document.addEventListener('DOMContentLoaded', function() {{
            const detectionGroups = document.querySelectorAll('.detection-group');

            // Hide boxes by default
            const boxes = document.querySelectorAll('.detection-box');
            boxes.forEach(box => {{
                box.style.display = 'none';
            }});

            // Hide labels by default
            const labels = document.querySelectorAll('.detection-label');
            labels.forEach(label => {{
                label.style.display = 'none';
            }});

            detectionGroups.forEach((group, index) => {{
                // Only add click handler to masks
                const mask = group.querySelector('.detection-mask');
                if (mask) {{
                    mask.style.cursor = 'pointer';
                    mask.addEventListener('click', function(e) {{
                        e.stopPropagation();
                        showTooltip(group, index, e);
                    }});
                }}
            }});

            // Hide tooltip when clicking outside
            document.addEventListener('click', function() {{
                hideTooltip();
            }});
        }});

        function showTooltip(group, index, event) {{
            // Remove previous active state
            if (activeDetection) {{
                activeDetection.classList.remove('active');
            }}

            // Set new active state
            activeDetection = group;
            group.classList.add('active');

            // Extract detection info
            const label = group.querySelector('.detection-label');
            const bbox = group.querySelector('.detection-box');
            const titleElement = group.querySelector('title');

            let labelText = 'Unknown';
            let score = 'N/A';

            if (label) {{
                const text = label.textContent.trim();
                const match = text.match(/(.+?)\\s*\\(([0-9.]+)\\)/);
                if (match) {{
                    labelText = match[1];
                    score = match[2];
                }}
            }} else if (titleElement) {{
                const titleMatch = titleElement.textContent.match(/ID: (\\d+) \\| (.+?) \\| Score: ([0-9.]+)/);
                if (titleMatch) {{
                    labelText = titleMatch[2];
                    score = titleMatch[3];
                }}
            }}

            // Get bounding box info
            const x = bbox ? Math.round(parseFloat(bbox.getAttribute('x'))) : 'N/A';
            const y = bbox ? Math.round(parseFloat(bbox.getAttribute('y'))) : 'N/A';
            const width = bbox ? Math.round(parseFloat(bbox.getAttribute('width'))) : 'N/A';
            const height = bbox ? Math.round(parseFloat(bbox.getAttribute('height'))) : 'N/A';

            // Build tooltip content
            tooltip.innerHTML = `
                <div class="tooltip-row"><span class="tooltip-label">ID:</span> ${{index}}</div>
                <div class="tooltip-row"><span class="tooltip-label">Label:</span> ${{labelText}}</div>
                <div class="tooltip-row"><span class="tooltip-label">Score:</span> ${{score}}</div>
                <div class="tooltip-row"><span class="tooltip-label">Position:</span> (${{x}}, ${{y}})</div>
                <div class="tooltip-row"><span class="tooltip-label">Size:</span> ${{width}} × ${{height}}</div>
            `;

            // Position tooltip near click
            const containerRect = document.getElementById('svg-container').getBoundingClientRect();
            const x_pos = event.clientX - containerRect.left + 15;
            const y_pos = event.clientY - containerRect.top + 15;

            tooltip.style.left = `${{x_pos}}px`;
            tooltip.style.top = `${{y_pos}}px`;
            tooltip.classList.add('visible');
        }}

        function hideTooltip() {{
            tooltip.classList.remove('visible');
            if (activeDetection) {{
                activeDetection.classList.remove('active');
                activeDetection = null;
            }}
        }}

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
