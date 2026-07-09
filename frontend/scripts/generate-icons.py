"""One-off script to generate PWA app icons. Not a runtime dependency,
run locally with `pip install Pillow` when icons need regenerating."""

from PIL import Image, ImageDraw

ACCENT = (20, 184, 166, 255)  # --accent turquoise
CORAL = (251, 113, 133, 255)  # --coral
WHITE = (255, 255, 255, 255)

OUTPUT_DIR = "public"


def draw_base(size: int, corner_radius_ratio: float = 0.22) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle(
        [(0, 0), (size - 1, size - 1)],
        radius=int(size * corner_radius_ratio),
        fill=ACCENT,
    )
    return img, draw


def draw_notebook_glyph(draw: ImageDraw.ImageDraw, size: int) -> None:
    # Simple notebook page + pencil stroke, echoing NotebookDoodle.tsx
    page_margin = size * 0.28
    page_box = [page_margin, size * 0.2, size - page_margin, size * 0.82]
    draw.rounded_rectangle(page_box, radius=size * 0.04, fill=WHITE)

    line_x0 = page_margin + size * 0.08
    line_x1 = size - page_margin - size * 0.08
    for i, y_ratio in enumerate([0.35, 0.48, 0.61]):
        y = size * y_ratio
        x1 = line_x1 if i != 2 else line_x0 + (line_x1 - line_x0) * 0.6
        draw.line([(line_x0, y), (x1, y)], fill=ACCENT, width=max(1, int(size * 0.018)))

    # Pencil stroke, diagonal, coral
    draw.line(
        [(size * 0.62, size * 0.78), (size * 0.86, size * 0.18)],
        fill=CORAL,
        width=max(2, int(size * 0.05)),
    )


def make_icon(size: int, maskable: bool = False) -> Image.Image:
    if maskable:
        # Maskable icons need the important content within the center ~80% safe zone.
        canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)
        draw.rectangle([(0, 0), (size, size)], fill=ACCENT)
        inner_size = int(size * 0.7)
        offset = (size - inner_size) // 2
        inner_draw = ImageDraw.Draw(canvas)
        draw_notebook_glyph_on = ImageDraw.Draw(canvas)
        # draw glyph centered within the safe zone
        _draw_glyph_centered(canvas, size, inner_size, offset)
        return canvas

    img, draw = draw_base(size)
    draw_notebook_glyph(draw, size)
    return img


def _draw_glyph_centered(canvas: Image.Image, size: int, inner_size: int, offset: int) -> None:
    glyph_layer = Image.new("RGBA", (inner_size, inner_size), (0, 0, 0, 0))
    glyph_draw = ImageDraw.Draw(glyph_layer)
    draw_notebook_glyph(glyph_draw, inner_size)
    canvas.paste(glyph_layer, (offset, offset), glyph_layer)


if __name__ == "__main__":
    make_icon(192).save(f"{OUTPUT_DIR}/icon-192.png")
    make_icon(512).save(f"{OUTPUT_DIR}/icon-512.png")
    make_icon(512, maskable=True).save(f"{OUTPUT_DIR}/icon-maskable-512.png")
    print("Icons written to", OUTPUT_DIR)
