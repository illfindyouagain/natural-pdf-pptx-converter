"""Regression tests for PDF conversion and browser settings."""
import io

import fitz
from fastapi.testclient import TestClient
from pptx import Presentation

from app import main
from app.converter import validate_pdf
from app.ocr import _group_words_into_lines
from app.pptx_generator import calculate_optimal_slide_size, create_pptx_from_blocks, create_empty_presentation

client = TestClient(main.app)


def sample_pdf(encrypted=False):
    with fitz.open() as doc:
        for text in ("First page of a native text document.", "Second page of a native text document."):
            page = doc.new_page()
            page.insert_text((72, 72), text)
        if encrypted:
            return doc.tobytes(encryption=fitz.PDF_ENCRYPT_AES_256, owner_pw="owner-test", user_pw="user-test")
        return doc.tobytes()


def test_real_conversion():
    response = client.post("/convert", files={"file": ("sample.pdf", sample_pdf(), "application/pdf")})
    assert response.status_code == 200, response.text
    pptx = Presentation(io.BytesIO(response.content))
    assert len(pptx.slides) == 2
    config = calculate_optimal_slide_size(612, 792)
    assert (pptx.slide_width, pptx.slide_height) == (config.width_emu, config.height_emu)
    for slide, expected in zip(pptx.slides, ("First page", "Second page")):
        text = "\n".join(s.text for s in slide.shapes if s.has_text_frame)
        assert expected in text


def test_multipart_settings_override_query(monkeypatch):
    observed = {}

    def fake_convert(pdf_content, ocr_langs, dehyphenate):
        observed.update(ocr_langs=ocr_langs, dehyphenate=dehyphenate)
        return b"test-pptx"

    monkeypatch.setattr(main, "pdf_to_pptx", fake_convert)
    monkeypatch.setattr(main, "get_available_ocr_languages", lambda: ["eng", "fra"])
    response = client.post(
        "/convert?ocr_languages=eng&dehyphenate=true",
        files={"file": ("sample.pdf", sample_pdf(), "application/pdf")},
        data={"ocr_languages": "fra", "dehyphenate": "false"},
    )
    assert response.status_code == 200, response.text
    assert observed == {"ocr_langs": "fra", "dehyphenate": False}
    response = client.post("/convert?ocr_languages=eng&dehyphenate=false",
                           files={"file": ("sample.pdf", sample_pdf(), "application/pdf")})
    assert response.status_code == 200
    assert observed == {"ocr_langs": "eng", "dehyphenate": False}


def test_unsupported_language(monkeypatch):
    monkeypatch.setattr(main, "get_available_ocr_languages", lambda: ["eng"])
    response = client.post("/convert", files={"file": ("sample.pdf", sample_pdf(), "application/pdf")},
                           data={"ocr_languages": "fra"})
    assert response.status_code == 400


def test_upload_size_limit(monkeypatch):
    monkeypatch.setattr(main, "MAX_UPLOAD_BYTES", 10)
    for endpoint in ("/convert", "/info"):
        response = client.post(endpoint, files={"file": ("sample.pdf", sample_pdf(), "application/pdf")})
        assert response.status_code == 413


def test_password_protected_pdf():
    pdf = sample_pdf(encrypted=True)
    assert not validate_pdf(pdf)
    for endpoint in ("/convert", "/info"):
        response = client.post(endpoint, files={"file": ("protected.pdf", pdf, "application/pdf")})
        assert response.status_code == 400


def test_title_only_and_blank_slides():
    config = calculate_optimal_slide_size(612, 792)
    pptx = Presentation(io.BytesIO(create_pptx_from_blocks([[(0, 0, 100, 100, "TITLE ONLY")], []], config)))
    text = "\n".join(s.text for s in pptx.slides[0].shapes if s.has_text_frame)
    assert text.count("TITLE ONLY") == 1
    assert len(pptx.slides[1].shapes) == 0
    empty = Presentation(io.BytesIO(create_empty_presentation(2, config)))
    assert len(empty.slides) == 2
    assert (empty.slide_width, empty.slide_height) == (config.width_emu, config.height_emu)


def test_ocr_groups_lines_by_full_hierarchy():
    data = {
        "text": ["First", "block", "Second", "block"],
        "conf": [95, 95, 95, 95],
        "page_num": [1, 1, 1, 1],
        "block_num": [1, 1, 2, 2],
        "par_num": [1, 1, 1, 1],
        "line_num": [1, 1, 1, 1],
        "left": [10, 50, 10, 60],
        "top": [10, 10, 100, 100],
        "width": [35, 35, 45, 35],
        "height": [20, 20, 20, 20],
    }
    blocks = _group_words_into_lines(data, 300, 612, 792)
    assert [block[4] for block in blocks] == ["First block", "Second block"]
