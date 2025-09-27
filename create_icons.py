#!/usr/bin/env python3
"""
Simple PWA Icon Generator for TestWeaver.AI
Creates placeholder icons in various sizes for PWA deployment
"""

from PIL import Image, ImageDraw, ImageFont
import os

def create_icon(size, output_path):
    """Create a simple TestWeaver.AI icon"""
    # Create a new image with a gradient background
    img = Image.new('RGBA', (size, size), (102, 126, 234, 255))  # #667eea

    # Create a circular gradient effect
    draw = ImageDraw.Draw(img)
    center = size // 2

    # Draw a robot icon (simple representation)
    # Robot head (circle)
    robot_color = (255, 255, 255, 255)
    robot_size = size // 3
    draw.ellipse(
        [(center - robot_size, center - robot_size),
         (center + robot_size, center + robot_size)],
        fill=robot_color
    )

    # Robot eyes
    eye_size = size // 20
    eye_spacing = size // 8
    left_eye_x = center - eye_spacing
    right_eye_x = center + eye_spacing
    eye_y = center - size // 10

    draw.ellipse(
        [(left_eye_x - eye_size, eye_y - eye_size),
         (left_eye_x + eye_size, eye_y + eye_size)],
        fill=(102, 126, 234, 255)
    )
    draw.ellipse(
        [(right_eye_x - eye_size, eye_y - eye_size),
         (right_eye_x + eye_size, eye_y + eye_size)],
        fill=(102, 126, 234, 255)
    )

    # Robot mouth (simple line)
    mouth_y = center + size // 8
    mouth_width = size // 6
    draw.line(
        [(center - mouth_width, mouth_y), (center + mouth_width, mouth_y)],
        fill=(102, 126, 234, 255),
        width=max(2, size // 40)
    )

    # Save the icon
    img.save(output_path, 'PNG')
    print(f"Created icon: {output_path}")

def create_favicon(size, output_path):
    """Create a simple favicon"""
    img = Image.new('RGBA', (size, size), (102, 126, 234, 255))
    draw = ImageDraw.Draw(img)

    # Simple "AI" text
    try:
        # Try to use a system font
        font_size = max(8, size // 3)
        font = ImageFont.load_default()
        draw.text((size//2, size//2), "AI", fill="white", anchor="mm", font=font)
    except:
        # Fallback to simple shapes
        draw.rectangle([size//4, size//4, 3*size//4, 3*size//4], fill="white")

    img.save(output_path, 'PNG')
    print(f"Created favicon: {output_path}")

def main():
    """Generate all required PWA icons"""
    icons_dir = "static/icons"

    # Ensure icons directory exists
    os.makedirs(icons_dir, exist_ok=True)

    # Create PWA icons in various sizes
    icon_sizes = [72, 96, 128, 144, 152, 192, 384, 512]
    for size in icon_sizes:
        output_path = os.path.join(icons_dir, f"icon-{size}x{size}.png")
        create_icon(size, output_path)

    # Create favicons
    favicon_sizes = [16, 32]
    for size in favicon_sizes:
        output_path = os.path.join(icons_dir, f"favicon-{size}x{size}.png")
        create_favicon(size, output_path)

    # Create Apple touch icon
    create_icon(180, os.path.join(icons_dir, "apple-touch-icon.png"))

    # Create Safari pinned tab icon (SVG)
    svg_content = '''<svg width="100" height="100" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="grad" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" style="stop-color:#667eea;stop-opacity:1" />
          <stop offset="100%" style="stop-color:#764ba2;stop-opacity:1" />
        </linearGradient>
      </defs>
      <rect width="100" height="100" fill="url(#grad)"/>
      <circle cx="50" cy="40" r="15" fill="white"/>
      <circle cx="42" cy="35" r="2" fill="#667eea"/>
      <circle cx="58" cy="35" r="2" fill="#667eea"/>
      <line x1="40" y1="50" x2="60" y2="50" stroke="#667eea" stroke-width="2"/>
    </svg>'''

    with open(os.path.join(icons_dir, "safari-pinned-tab.svg"), 'w') as f:
        f.write(svg_content)

    print("\n✅ All PWA icons created successfully!")
    print("Icons are ready for deployment.")

if __name__ == "__main__":
    main()
