# Desktop PDF Splitter

A modern desktop application built with Python and Tkinter for splitting PDF files.

## Features
- **Split All Pages**: Extract every page of a PDF into individual single-page files.
- **Custom Page Range**: Parse and extract user-defined page ranges (e.g., `1-3, 5, 7-10`).
- **Chunk Splitting**: Split a large PDF into fixed page-count chunks (e.g., every 5 pages).
- **Threaded UI**: Responsive Tkinter interface with progress tracking and non-blocking worker threads.
- **Custom Naming**: Configure custom file prefixes and formatted output filenames.

## Setup and Installation

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the application:
   ```bash
   python main.py
   ```

## Running Tests

Run unit tests using pytest:
```bash
pytest
```
