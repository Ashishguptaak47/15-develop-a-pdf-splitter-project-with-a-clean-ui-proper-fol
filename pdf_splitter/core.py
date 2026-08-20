import os
from typing import List, Set
from pypdf import PdfReader, PdfWriter


def parse_page_ranges(range_str: str, max_pages: int) -> List[int]:
    """
    Parse page range strings like '1-3, 5, 8-10' into 0-indexed page indices.
    """
    pages: Set[int] = set()
    parts = [p.strip() for p in range_str.split(',') if p.strip()]
    for part in parts:
        if '-' in part:
            subparts = part.split('-')
            if len(subparts) != 2:
                raise ValueError(f"Invalid range format: '{part}'")
            try:
                start, end = int(subparts[0]), int(subparts[1])
            except ValueError:
                raise ValueError(f"Range bounds must be integers: '{part}'")
            if start > end:
                raise ValueError(f"Start page {start} cannot be greater than end page {end}")
            for p in range(start, end + 1):
                if 1 <= p <= max_pages:
                    pages.add(p - 1)
        else:
            try:
                p = int(part)
            except ValueError:
                raise ValueError(f"Invalid page number: '{part}'")
            if 1 <= p <= max_pages:
                pages.add(p - 1)
    return sorted(list(pages))


def split_pdf_all(input_path: str, output_dir: str, prefix: str = "page") -> List[str]:
    """Split input PDF into individual 1-page PDF files."""
    reader = PdfReader(input_path)
    output_files = []
    os.makedirs(output_dir, exist_ok=True)
    total_pages = len(reader.pages)
    padding = len(str(total_pages))

    for idx, page in enumerate(reader.pages):
        writer = PdfWriter()
        writer.add_page(page)
        filename = f"{prefix}_{str(idx + 1).zfill(padding)}.pdf"
        out_path = os.path.join(output_dir, filename)
        with open(out_path, "wb") as out_f:
            writer.write(out_f)
        output_files.append(out_path)
    return output_files


def split_pdf_ranges(input_path: str, output_dir: str, range_str: str, prefix: str = "split") -> List[str]:
    """Extract selected page ranges into a new PDF document."""
    reader = PdfReader(input_path)
    max_pages = len(reader.pages)
    indices = parse_page_ranges(range_str, max_pages)
    if not indices:
        raise ValueError("No valid pages match the requested range.")

    os.makedirs(output_dir, exist_ok=True)
    writer = PdfWriter()
    for idx in indices:
        writer.add_page(reader.pages[idx])

    out_filename = f"{prefix}_extracted.pdf"
    out_path = os.path.join(output_dir, out_filename)
    with open(out_path, "wb") as out_f:
        writer.write(out_f)
    return [out_path]


def split_pdf_chunks(input_path: str, output_dir: str, chunk_size: int, prefix: str = "chunk") -> List[str]:
    """Split input PDF into chunks of a fixed page count."""
    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than 0.")

    reader = PdfReader(input_path)
    total_pages = len(reader.pages)
    output_files = []
    os.makedirs(output_dir, exist_ok=True)

    num_chunks = (total_pages + chunk_size - 1) // chunk_size
    padding = len(str(num_chunks))

    for i in range(0, total_pages, chunk_size):
        writer = PdfWriter()
        for page in reader.pages[i:i + chunk_size]:
            writer.add_page(page)
        chunk_index = (i // chunk_size) + 1
        out_filename = f"{prefix}_{str(chunk_index).zfill(padding)}.pdf"
        out_path = os.path.join(output_dir, out_filename)
        with open(out_path, "wb") as out_f:
            writer.write(out_f)
        output_files.append(out_path)
    return output_files
