from pathlib import Path
from pdf2image import convert_from_path
from PIL import Image, ImageOps, ImageDraw

root = Path("project_sources")
out = Path("reports/_phase2_review")
out.mkdir(parents=True, exist_ok=True)
targets = [
    (root / "analysis/Braking_Bad_Experimental_Work_and_Results.pdf", "experimental"),
    (root / "Math Model/Braking_Bad_Methodology & Problem Formulation.pdf", "model"),
]
for path, name in targets:
    pages = convert_from_path(
        str(path), dpi=144,
        poppler_path=r"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1205-1369-0_26.1205.1369.0_x64__3k8sg7r9htsxt\dependencies\native\poppler\Library\bin",
    )
    tiles = []
    for i, image in enumerate(pages):
        image.thumbnail((520, 690))
        canvas = Image.new("RGB", (540, 730), "white")
        canvas.paste(image, ((540-image.width)//2, 25))
        ImageDraw.Draw(canvas).text((12, 5), f"{name} - printed/source page {i+1}", fill="black")
        tiles.append(canvas)
        highres = convert_from_path(
            str(path), dpi=240, first_page=i+1, last_page=i+1,
            poppler_path=r"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1205-1369-0_26.1205.1369.0_x64__3k8sg7r9htsxt\dependencies\native\poppler\Library\bin",
        )[0]
        highres.save(out / f"{name}_page_{i+1:02}.png")
    for start in range(0, len(tiles), 4):
        sheet = Image.new("RGB", (1080, 1460), "#d8d8d8")
        for j, tile in enumerate(tiles[start:start+4]):
            x = (j % 2) * 540
            y = (j // 2) * 730
            sheet.paste(tile, (x, y))
        sheet.save(out / f"{name}_contact_{start//4+1:02}.jpg", quality=90)
    (out / f"{name}_pages.txt").write_text(f"Pages: {len(pages)}\n", encoding="utf-8")
