import os
import tempfile
import pytest
from pypdf import PdfWriter, PdfReader
from pdf_splitter.core import parse_page_ranges, split_pdf_all, split_pdf_ranges, split_pdf_chunks


@pytest.fixture
def sample_pdf():
    """Generates a temporary 5-page PDF file for testing."""
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        writer = PdfWriter()
        for _ in range(5):
            writer.add_blank_page(width=200, height=200)
        writer.write(tmp)
        path = tmp.name

    yield path

    if os.path.exists(path):
        os.remove(path)


def test_parse_page_ranges():
    indices = parse_page_ranges("1-3, 5", max_pages=5)
    assert indices == [0, 1, 2, 4]

    out_of_bounds = parse_page_ranges("1-10", max_pages=3)
    assert out_of_bounds == [0, 1, 2]

    with pytest.raises(ValueError):
        parse_page_ranges("5-2", max_pages=10)

    with pytest.raises(ValueError):
        parse_page_ranges("abc", max_pages=5)


def test_split_pdf_all(sample_pdf):
    with tempfile.TemporaryDirectory() as temp_dir:
        out_files = split_pdf_all(sample_pdf, temp_dir, prefix="all_test")
        assert len(out_files) == 5
        for f in out_files:
            assert os.path.exists(f)
            reader = PdfReader(f)
            assert len(reader.pages) == 1


def test_split_pdf_ranges(sample_pdf):
    with tempfile.TemporaryDirectory() as temp_dir:
        out_files = split_pdf_ranges(sample_pdf, temp_dir, "2-4", prefix="range_test")
        assert len(out_files) == 1
        assert os.path.exists(out_files[0])
        reader = PdfReader(out_files[0])
        assert len(reader.pages) == 3


def test_split_pdf_chunks(sample_pdf):
    with tempfile.TemporaryDirectory() as temp_dir:
        out_files = split_pdf_chunks(sample_pdf, temp_dir, chunk_size=2, prefix="chunk_test")
        assert len(out_files) == 3
        
        reader1 = PdfReader(out_files[0])
        assert len(reader1.pages) == 2
        
        reader3 = PdfReader(out_files[2])
        assert len(reader3.pages) == 1
