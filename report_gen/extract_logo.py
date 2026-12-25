"""
Extract the official AKTU / university logo from page 1 of
HimaRakshak_Project_Report_Revised1.pdf into report_gen/assets/.
"""

import os
import pymupdf

BASE_DIR = os.path.dirname(__file__)
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

CANDIDATE_PDFS = [
    os.path.join(BASE_DIR, "..", "HimaRakshak_Project_Report_Revised1.pdf"),
    "/Users/vishalkashyap/.gemini/antigravity/brain/5ffaa631-c142-4a53-9250-76c281931599/.user_uploaded/media_1798124490609_f3842fe0.pdf",
]


def main():
    pdf_path = next((p for p in CANDIDATE_PDFS if os.path.exists(p)), None)
    if not pdf_path:
        raise FileNotFoundError("Could not locate HimaRakshak_Project_Report_Revised1.pdf")

    doc = pymupdf.open(pdf_path)
    page = doc[0]
    images = page.get_images(full=True)
    if not images:
        raise RuntimeError("No images found on page 1 of reference PDF")

    saved = []
    for idx, img in enumerate(images, start=1):
        xref = img[0]
        base = doc.extract_image(xref)
        ext = base.get("ext", "png")
        out_name = "aktu_logo." + ext if idx == 1 else f"cover_image_{idx}.{ext}"
        out_path = os.path.join(ASSETS_DIR, out_name)
        with open(out_path, "wb") as f:
            f.write(base["image"])
        saved.append((out_path, base.get("width"), base.get("height")))

    for path, w, h in saved:
        print(f"Extracted: {path} ({w}x{h})")


if __name__ == "__main__":
    main()
