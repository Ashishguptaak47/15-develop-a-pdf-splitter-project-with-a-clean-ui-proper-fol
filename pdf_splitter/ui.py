import os
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pdf_splitter.core import split_pdf_all, split_pdf_ranges, split_pdf_chunks


class PDFSplitterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PDF Splitter Tool")
        self.geometry("560x440")
        self.resizable(False, False)

        self.style = ttk.Style(self)
        self.style.theme_use("clam")

        self._build_ui()

    def _build_ui(self):
        # Header
        header_frame = ttk.Frame(self, padding="12")
        header_frame.pack(fill=tk.X)
        ttk.Label(header_frame, text="PDF Document Splitter", font=("Helvetica", 15, "bold")).pack(anchor=tk.W)
        ttk.Label(header_frame, text="Easily split, chunk, or extract pages from your PDF files.", font=("Helvetica", 9)).pack(anchor=tk.W)

        # Files Selection
        files_frame = ttk.LabelFrame(self, text=" File Configuration ", padding="10")
        files_frame.pack(fill=tk.X, padx=12, pady=5)

        ttk.Label(files_frame, text="Input PDF:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.input_entry = ttk.Entry(files_frame, width=42)
        self.input_entry.grid(row=0, column=1, padx=5, pady=2)
        ttk.Button(files_frame, text="Browse...", command=self._browse_input).grid(row=0, column=2, pady=2)

        ttk.Label(files_frame, text="Output Folder:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.output_entry = ttk.Entry(files_frame, width=42)
        self.output_entry.grid(row=1, column=1, padx=5, pady=2)
        ttk.Button(files_frame, text="Browse...", command=self._browse_output).grid(row=1, column=2, pady=2)

        # Split Options
        mode_frame = ttk.LabelFrame(self, text=" Split Options ", padding="10")
        mode_frame.pack(fill=tk.X, padx=12, pady=5)

        self.split_mode = tk.StringVar(value="all")

        ttk.Radiobutton(
            mode_frame, text="Extract all pages into single PDFs", value="all",
            variable=self.split_mode, command=self._update_input_states
        ).grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=2)

        ttk.Radiobutton(
            mode_frame, text="Extract Page Range:", value="range",
            variable=self.split_mode, command=self._update_input_states
        ).grid(row=1, column=0, sticky=tk.W, pady=2)

        self.range_entry = ttk.Entry(mode_frame, width=20)
        self.range_entry.insert(0, "1-3, 5")
        self.range_entry.grid(row=1, column=1, sticky=tk.W, padx=5, pady=2)
        ttk.Label(mode_frame, text="(e.g., 1-5, 8, 11-13)", font=("Helvetica", 8)).grid(row=1, column=2, sticky=tk.W)

        ttk.Radiobutton(
            mode_frame, text="Split in Page Chunks:", value="chunk",
            variable=self.split_mode, command=self._update_input_states
        ).grid(row=2, column=0, sticky=tk.W, pady=2)

        self.chunk_spinbox = ttk.Spinbox(mode_frame, from_=1, to=500, width=6)
        self.chunk_spinbox.set(2)
        self.chunk_spinbox.grid(row=2, column=1, sticky=tk.W, padx=5, pady=2)

        ttk.Label(mode_frame, text="Filename Prefix:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.prefix_entry = ttk.Entry(mode_frame, width=20)
        self.prefix_entry.insert(0, "split")
        self.prefix_entry.grid(row=3, column=1, sticky=tk.W, padx=5, pady=5)

        # Footer / Action
        action_frame = ttk.Frame(self, padding="12")
        action_frame.pack(fill=tk.X)

        self.progress = ttk.Progressbar(action_frame, mode="indeterminate")
        self.progress.pack(fill=tk.X, pady=(0, 8))

        self.status_label = ttk.Label(action_frame, text="Ready", font=("Helvetica", 9))
        self.status_label.pack(anchor=tk.W, pady=(0, 8))

        self.split_button = ttk.Button(action_frame, text="Start Splitting", command=self._start_split_thread)
        self.split_button.pack(fill=tk.X, ipady=3)

        self._update_input_states()

    def _browse_input(self):
        file_path = filedialog.askopenfilename(title="Select PDF File", filetypes=[("PDF Files", "*.pdf")])
        if file_path:
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, file_path)
            if not self.output_entry.get().strip():
                self.output_entry.insert(0, os.path.dirname(file_path))

    def _browse_output(self):
        folder_path = filedialog.askdirectory(title="Select Output Directory")
        if folder_path:
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, folder_path)

    def _update_input_states(self):
        mode = self.split_mode.get()
        self.range_entry.config(state="normal" if mode == "range" else "disabled")
        self.chunk_spinbox.config(state="normal" if mode == "chunk" else "disabled")

    def _start_split_thread(self):
        input_path = self.input_entry.get().strip()
        output_dir = self.output_entry.get().strip()

        if not input_path or not os.path.isfile(input_path):
            messagebox.showerror("Invalid Input", "Please select a valid input PDF file.")
            return
        if not output_dir:
            messagebox.showerror("Invalid Output", "Please select an output directory.")
            return

        self.split_button.config(state="disabled")
        self.progress.start(10)
        self.status_label.config(text="Processing PDF, please wait...")

        threading.Thread(target=self._run_split, args=(input_path, output_dir), daemon=True).start()

    def _run_split(self, input_path: str, output_dir: str):
        mode = self.split_mode.get()
        prefix = self.prefix_entry.get().strip() or "output"
        try:
            if mode == "all":
                results = split_pdf_all(input_path, output_dir, prefix)
            elif mode == "range":
                range_str = self.range_entry.get().strip()
                results = split_pdf_ranges(input_path, output_dir, range_str, prefix)
            elif mode == "chunk":
                chunk_size = int(self.chunk_spinbox.get())
                results = split_pdf_chunks(input_path, output_dir, chunk_size, prefix)
            else:
                raise ValueError("Unknown mode selected.")

            self.after(0, self._on_success, len(results))
        except Exception as err:
            self.after(0, self._on_failure, str(err))

    def _on_success(self, count: int):
        self.progress.stop()
        self.split_button.config(state="normal")
        self.status_label.config(text=f"Completed: Generated {count} file(s).")
        messagebox.showinfo("Success", f"PDF process finished successfully! Created {count} file(s).")

    def _on_failure(self, error_message: str):
        self.progress.stop()
        self.split_button.config(state="normal")
        self.status_label.config(text="An error occurred.")
        messagebox.showerror("Error", f"Failed to split PDF:
{error_message}")
