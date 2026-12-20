from PIL import Image, ImageDraw
from pathlib import Path

folder = Path("static/icons")
folder.mkdir(parents=True, exist_ok=True)

img = Image.new("RGB", (512, 512), "#123D2B")
draw = ImageDraw.Draw(img)

# Shield
draw.polygon([
    (256, 65),
    (420, 125),
    (400, 310),
    (350, 390),
    (256, 455),
    (162, 390),
    (112, 310),
    (92, 125)
], fill="#E8F5E9")

# Plant stem
draw.line(
    [(256, 365), (256, 205)],
    fill="#205D3B",
    width=20
)

# Green leaves
draw.ellipse(
    (145, 145, 265, 255),
    fill="#43A047"
)

draw.ellipse(
    (250, 115, 365, 230),
    fill="#66BB6A"
)

# Plus symbol
draw.rounded_rectangle(
    (330, 280, 360, 370),
    radius=8,
    fill="#205D3B"
)

draw.rounded_rectangle(
    (300, 310, 390, 340),
    radius=8,
    fill="#205D3B"
)

# Save both icons
for size in [192, 512]:

    icon = img.resize(
        (size, size),
        Image.Resampling.LANCZOS
    )

    icon.save(folder / f"icon-{size}.png")

    print(f"[OK] icon-{size}.png created")

print("AgriGuard+ icons ready!")