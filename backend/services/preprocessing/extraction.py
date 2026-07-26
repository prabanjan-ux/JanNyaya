import fitz
from paddleocr import PaddleOCR
from docx import Document
from PIL import Image
import cv2
import numpy as np
from pathlib import Path
import os
from io import BytesIO

MAX_PAGES=50

ocr = PaddleOCR(
    lang="en",
    use_doc_orientation_classify=False,
    use_doc_unwarping=False,
    use_textline_orientation=False,
)

def preprocess_image(image):
    if isinstance(image,Image.Image):
        image=np.array(image)
    if len(image.shape)==3:
        image=cv2.cvtColor(image,cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(image,cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray,(3,3),0)
    gray = cv2.threshold(gray,0,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU)[1]
    return gray

def ocr_image(image):
    processed = preprocess_image(image)
    results = ocr.predict(processed)
    text=[]
    for page in results:
        text.extend(
            t for t in page["rec_texts"]
            if t.strip()
        )
    return "\n".join(text)

def extract_pdf(file_path):
    pages = []

    with fitz.open(file_path) as doc:
        if len(doc) > MAX_PAGES:
            raise ValueError(
                f"PDF exceeds the maximum allowed limit of "
                f"{MAX_PAGES} pages."
            )
        for page_no, page in enumerate(doc, start=1):
            text = page.get_text("text").strip()
            ocr_used=False
            if not text:
                pix = page.get_pixmap(dpi=300)
                img = Image.frombytes(
                    "RGB",
                    (pix.width, pix.height),
                    pix.samples
                )
                text = ocr_image(img)
                ocr_used=True
            pages.append({
                "page_number": page_no,
                "text": text,
                "ocr_used":ocr_used
            })

    return {
        "file_name": os.path.basename(file_path),
        "file_type": "pdf",
        "total_pages": len(pages),
        "pages": pages
    }

def extract_image(file_path):

    img = Image.open(file_path)
    text = ocr_image(img)
    return {
        "file_name": os.path.basename(file_path),
        "file_type": "image",
        "total_pages": 1,
        "pages": [
            {
                "page_number": 1,
                "text": text,
                "ocr_used":True
            }
        ]
    }

def extract_docx(file_path):
    doc = Document(file_path)
    extracted = []
    ocr_used=False
    for para in doc.paragraphs:
        if para.text.strip():
            extracted.append(para.text)
    image_count = 1
    for rel in doc.part.rels.values():
        if "image" not in rel.target_ref:
            continue
        try:
            image = Image.open(
                BytesIO(rel.target_part.blob)
            )
            text = ocr_image(image)
            ocr_used=True
            if text.strip():
                extracted.append(
                    f"\n----- IMAGE {image_count} OCR -----\n{text}"
                )
            image_count += 1
        except Exception:
            continue
    return {
        "file_name": os.path.basename(file_path),
        "file_type": "docx",
        "total_pages": 1,
        "pages": [
            {
                "page_number": 1,
                "text": "\n".join(extracted),
                "ocr_used":ocr_used
            }
        ]
    }

def extract_txt(file_path):
    with open(file_path,"r",encoding="utf-8",errors="ignore") as f:
        text = f.read()

        return{
            "file_name":os.path.basename(file_path),
            "file_type":"txt",
            "total_pages":1,
            "pages":[
                {
                    "page_number":1,
                    "text":text,
                    "ocr_used":False
                }
            ]
        }

def extract_text(file_path):

    ext = Path(file_path).suffix.lower()
    if ext == ".pdf":
        return extract_pdf(file_path)
    elif ext in [".png", ".jpg", ".jpeg", ".bmp", ".webp", ".tiff"]:
        return extract_image(file_path)
    elif ext == ".docx":
        return extract_docx(file_path)
    elif ext == ".txt":
        return extract_txt(file_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")
