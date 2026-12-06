"""
ConvertToMD - Markdown Converter & Combiner
Single-file Python/tkinter desktop app.
Converts .docx/.pptx/.pdf/.xlsx/.csv/.txt/.html to .md
and/or combines multiple .md files into one master file.
"""

import os
import sys
import json
import threading
import queue
import shutil
import tempfile
import time
import re
from pathlib import Path
from datetime import datetime

# ─────────────────────────────────────────────────────────────────────────────
# PERSISTENT SETTINGS  (saved to %APPDATA%\MDTool\config.json)
# ─────────────────────────────────────────────────────────────────────────────

_CFG_PATH = Path(os.environ.get("APPDATA", Path.home())) / "MDTool" / "config.json"

def load_settings() -> dict:
    """Load saved settings; return empty dict if missing or unreadable."""
    try:
        return json.loads(_CFG_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}

def save_settings(data: dict):
    """Persist settings dict to disk; silently ignore write errors."""
    try:
        _CFG_PATH.parent.mkdir(parents=True, exist_ok=True)
        _CFG_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except Exception:
        pass

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

# Try to import customtkinter for a modern look; fall back to plain tkinter
try:
    import customtkinter as ctk
    CTK = True
except ImportError:
    CTK = False

# Drag-and-drop support (optional; works when tkinterdnd2 is installed)
try:
    from tkinterdnd2 import TkinterDnD, DND_FILES
    DND = True
except ImportError:
    DND = False

# ─────────────────────────────────────────────────────────────────────────────
# COLOUR PALETTE
# Every value is a (light, dark) tuple — ctk accepts these directly and
# auto-picks the right one when the appearance mode changes.
# ─────────────────────────────────────────────────────────────────────────────

_BG       = ("#f0f2f5", "#1e1e1e")   # window background
_CARD     = ("#ffffff", "#2b2b2b")   # panel / card
_CARD2    = ("#ebebeb", "#333333")   # input field, secondary button
_BORDER   = ("#dde0e6", "#3d3d3d")   # subtle border
_TEXT     = ("#111111", "#e0e0e0")   # primary text
_SUB      = ("#666666", "#888888")   # secondary / label text
_OK       = ("#16a34a", "#4caf50")   # Done (green)
_ERR      = ("#dc2626", "#f44336")   # Failed (red)
_ACCENT   = ("#2563eb", "#4a9eff")   # primary button blue
_ACCHOV   = ("#1a4fd0", "#3a8eee")   # accent hover
_FONT     = "Segoe UI"


def _pick(color_tuple, dark: bool) -> str:
    """Return the light or dark hex value from a (light, dark) tuple."""
    return color_tuple[1] if dark else color_tuple[0]


# ─────────────────────────────────────────────────────────────────────────────
# CONVERSION HELPERS
# ─────────────────────────────────────────────────────────────────────────────

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".gif"}
CONVERTIBLE_EXT = {".pptx", ".docx", ".pdf", ".xlsx", ".csv", ".txt", ".html"} | IMAGE_EXT
ALL_EXT = CONVERTIBLE_EXT | {".md"}

# Embedded images smaller than this (px, either side) are icons/bullets – skip.
_MIN_OCR_PX = 80
_PDF_OCR_ZOOM = 2.8          # ~200 dpi page render for scanned pages
_MIN_PAGE_TEXT = 20          # chars; fewer than this = treat the PDF page as an image


# ── Windows OCR (offline, built into Windows 10/11) ──────────────────────────

_ocr_engine = None


def _get_ocr_engine():
    global _ocr_engine
    if _ocr_engine is None:
        from winrt.windows.media.ocr import OcrEngine
        _ocr_engine = OcrEngine.try_create_from_user_profile_languages()
        if _ocr_engine is None:
            raise RuntimeError(
                "Windows OCR is not available: no OCR language pack installed. "
                "Add one in Settings > Time & language > Language & region.")
    return _ocr_engine


async def _ocr_async(image_bytes: bytes) -> str:
    from winrt.windows.media.ocr import OcrEngine
    from winrt.windows.graphics.imaging import BitmapDecoder
    from winrt.windows.storage.streams import InMemoryRandomAccessStream, DataWriter
    engine = _get_ocr_engine()
    stream = InMemoryRandomAccessStream()
    writer = DataWriter(stream)
    writer.write_bytes(image_bytes)
    await writer.store_async()
    writer.detach_stream()
    stream.seek(0)
    decoder = await BitmapDecoder.create_async(stream)
    bitmap = await decoder.get_software_bitmap_async()
    if max(bitmap.pixel_width, bitmap.pixel_height) > OcrEngine.max_image_dimension:
        raise ValueError("image too large for Windows OCR")
    result = await engine.recognize_async(bitmap)
    return "\n".join(line.text for line in result.lines).strip()


def ocr_image_bytes(image_bytes: bytes) -> str:
    """OCR an encoded image (png/jpg/bmp/gif/tiff). Returns '' if no text."""
    import asyncio
    return asyncio.run(_ocr_async(image_bytes))


def _ocr_embedded(blobs, log):
    """OCR a list of (label, bytes); returns [(label, text)] for those with text.
    Identical images (logos repeated on every slide) are only read once."""
    import hashlib
    seen, found = set(), []
    for label, blob in blobs:
        h = hashlib.md5(blob).hexdigest()
        if h in seen:
            continue
        seen.add(h)
        try:
            text = ocr_image_bytes(blob)
        except RuntimeError:
            raise
        except Exception as exc:          # e.g. EMF/WMF or corrupt image
            log(f"image skipped ({label}): {exc}")
            continue
        if len(text) >= 3:
            found.append((label, text))
    return found


def _image_section(found) -> str:
    if not found:
        return ""
    parts = ["\n\n---\n\n## Text found in images\n"]
    for label, text in found:
        parts.append(f"\n**{label}**\n\n```text\n{text}\n```\n")
    return "".join(parts)


# ── Per-format converters ────────────────────────────────────────────────────

def _pdf_to_markdown(src_path: Path, log) -> str:
    import pymupdf as fitz
    doc = fitz.open(str(src_path))
    try:
        n_pages = doc.page_count
        page_text = [doc[i].get_text().strip() for i in range(n_pages)]
        image_only = [i for i, t in enumerate(page_text) if len(t) < _MIN_PAGE_TEXT]

        def page_images(i):
            out = []
            for img in doc[i].get_images(full=True):
                try:
                    pix = fitz.Pixmap(doc, img[0])
                    if pix.width < _MIN_OCR_PX or pix.height < _MIN_OCR_PX:
                        continue
                    if pix.n - pix.alpha >= 4:
                        pix = fitz.Pixmap(fitz.csRGB, pix)
                    out.append((f"Page {i+1}", pix.tobytes("png")))
                except Exception:
                    continue
            return out

        if not image_only:
            # Normal text PDF: markitdown gives the best structure.
            from markitdown import MarkItDown
            text = MarkItDown().convert(str(src_path)).text_content or ""
            blobs = [b for i in range(n_pages) for b in page_images(i)]
            if blobs:
                log(f"OCR on {len(blobs)} embedded image(s)...")
                text += _image_section(_ocr_embedded(blobs, log))
            return text

        # Scanned / mixed PDF: build page by page, OCR the image-only pages.
        log(f"{len(image_only)} of {n_pages} page(s) have no text layer – running OCR...")
        parts = []
        for i in range(n_pages):
            if i in image_only:
                pix = doc[i].get_pixmap(matrix=fitz.Matrix(_PDF_OCR_ZOOM, _PDF_OCR_ZOOM))
                try:
                    txt = ocr_image_bytes(pix.tobytes("png"))
                except RuntimeError:
                    raise
                except Exception as exc:
                    log(f"page {i+1} OCR failed: {exc}")
                    txt = ""
                log(f"OCR page {i+1}/{n_pages}")
            else:
                txt = page_text[i]
                blobs = page_images(i)
                if blobs:
                    txt += _image_section(_ocr_embedded(blobs, log))
            if txt.strip():
                parts.append(f"## Page {i+1}\n\n{txt.strip()}")
        return "\n\n".join(parts)
    finally:
        doc.close()


def _pptx_to_markdown(src_path: Path, log) -> str:
    from markitdown import MarkItDown
    text = MarkItDown().convert(str(src_path)).text_content or ""
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE

    def walk(shapes):
        for sh in shapes:
            if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
                yield from walk(sh.shapes)
            elif sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
                yield sh

    blobs = []
    for n, slide in enumerate(Presentation(str(src_path)).slides, 1):
        for sh in walk(slide.shapes):
            try:
                blobs.append((f"Slide {n}", sh.image.blob))
            except Exception:
                pass
    if blobs:
        log(f"OCR on {len(blobs)} picture(s)...")
        text += _image_section(_ocr_embedded(blobs, log))
    return text


def _docx_to_markdown(src_path: Path, log) -> str:
    import zipfile
    from markitdown import MarkItDown
    text = MarkItDown().convert(str(src_path)).text_content or ""
    blobs = []
    with zipfile.ZipFile(str(src_path)) as z:
        for name in z.namelist():
            if name.startswith("word/media/"):
                blobs.append((Path(name).name, z.read(name)))
    if blobs:
        log(f"OCR on {len(blobs)} picture(s)...")
        text += _image_section(_ocr_embedded(blobs, log))
    return text


def convert_to_markdown(src_path: Path, log=lambda msg: None) -> str:
    """
    Convert a file to Markdown text and return it as a string.
    .md files are returned as-is (read raw).
    PDF / PPTX / DOCX / images also get Windows OCR for image content.
    Everything else goes through markitdown.
    Raises on failure so the caller can mark the file as Failed.
    """
    ext = src_path.suffix.lower()
    if ext == ".md":
        return _read_text(src_path)
    if ext == ".pdf":
        return _pdf_to_markdown(src_path, log)
    if ext == ".pptx":
        return _pptx_to_markdown(src_path, log)
    if ext == ".docx":
        return _docx_to_markdown(src_path, log)
    if ext in IMAGE_EXT:
        log("OCR on image...")
        return ocr_image_bytes(src_path.read_bytes())
    from markitdown import MarkItDown
    md = MarkItDown()
    result = md.convert(str(src_path))
    return result.text_content


def _read_text(path: Path) -> str:
    """Read a text file, tolerating encoding issues."""
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8", errors="replace")


# ─────────────────────────────────────────────────────────────────────────────
# CORE LOGIC  (runs in background thread; communicates via a queue)
# ─────────────────────────────────────────────────────────────────────────────

class ProcessingJob:
    """Holds all parameters for a single run."""
    def __init__(self, files, mode, output_dir, combine_name,
                 sort_order, add_heading, add_separator,
                 save_individual, overwrite):
        self.files         = files
        self.mode          = mode           # "convert" | "combine" | "both"
        self.output_dir    = output_dir
        self.combine_name  = combine_name
        self.sort_order    = sort_order     # "name" | "path" | "listed"
        self.add_heading   = add_heading
        self.add_separator = add_separator
        self.save_individual = save_individual
        self.overwrite     = overwrite


def run_job(job: ProcessingJob, q: queue.Queue, cancel_event: threading.Event):
    """
    Main worker function. Posts progress messages to q.
    Message types:
        ("log",   str)          – a line of text for the log box
        ("prog",  int, int)     – current, total
        ("status", str, str)    – file path → new status string
        ("done",  dict)         – summary dict
        ("error", str)          – fatal error
    """
    def post(msg):
        q.put(msg)

    post(("log", f"[{_ts()}] Starting run – mode: {job.mode}"))
    post(("log", f"[{_ts()}] Output folder: {job.output_dir}"))

    # ── Resolve & filter input files ──────────────────────────────────────
    # Only exclude the specific output files we would write this run —
    # NOT everything in the output folder (source files may live there too).
    out_dir_resolved = job.output_dir.resolve()
    combine_out = (out_dir_resolved / job.combine_name).resolve()

    would_write = {combine_out}
    if job.save_individual and job.mode in ("convert", "both"):
        for p in job.files:
            if p.suffix.lower() != ".md":
                would_write.add((out_dir_resolved / (p.stem + ".md")).resolve())

    files = []
    for p in job.files:
        pr = p.resolve()
        if pr in would_write:
            post(("log", f"  Skipping (is an output file): {p.name}"))
            post(("status", str(p), "Skipped"))
            continue
        files.append(p)

    if not files:
        post(("error", "No usable input files after filtering."))
        return

    # ── Sort ──────────────────────────────────────────────────────────────
    if job.sort_order == "name":
        files.sort(key=lambda p: p.name.lower())
    elif job.sort_order == "path":
        files.sort(key=lambda p: str(p).lower())

    total = len(files)
    post(("prog", 0, total))

    stats = {"processed": 0, "converted": 0, "combined": 0,
             "skipped": 0, "failed": 0, "failures": []}

    job.output_dir.mkdir(parents=True, exist_ok=True)

    md_texts = []
    name_counts = {}
    for p in files:
        name_counts[p.name] = name_counts.get(p.name, 0) + 1

    for i, src in enumerate(files):
        if cancel_event.is_set():
            post(("log", f"[{_ts()}] Cancelled by user."))
            break

        post(("log", f"  [{i+1}/{total}] Processing: {src.name}"))
        ext = src.suffix.lower()

        if ext not in ALL_EXT:
            post(("log", f"    Unsupported type, skipping."))
            post(("status", str(src), "Skipped"))
            stats["skipped"] += 1
            post(("prog", i+1, total))
            continue

        try:
            md_text = convert_to_markdown(
                src, log=lambda m: post(("log", f"    {m}")))
        except Exception as exc:
            post(("log", f"    FAILED: {exc}"))
            post(("status", str(src), "Failed"))
            stats["failed"] += 1
            stats["failures"].append((str(src), str(exc)))
            post(("prog", i+1, total))
            continue

        if not md_text or not md_text.strip():
            post(("log", f"    Empty/whitespace file, skipping."))
            post(("status", str(src), "Skipped"))
            stats["skipped"] += 1
            post(("prog", i+1, total))
            continue

        stats["processed"] += 1
        post(("status", str(src), "Done"))

        if job.mode in ("convert", "both") and ext != ".md":
            if job.save_individual:
                out_name = src.stem + ".md"
                out_path = job.output_dir / out_name
                if not job.overwrite and out_path.exists():
                    counter = 1
                    while out_path.exists():
                        out_path = job.output_dir / f"{src.stem}_{counter}.md"
                        counter += 1
                out_path.write_text(md_text, encoding="utf-8")
                post(("log", f"    Saved: {out_path.name}"))
                stats["converted"] += 1

        if job.mode in ("combine", "both"):
            if job.mode == "combine" and ext != ".md":
                pass
            else:
                md_texts.append((src, md_text))

    # ── Combine ───────────────────────────────────────────────────────────
    if job.mode in ("combine", "both") and not cancel_event.is_set():
        if not md_texts:
            post(("log", f"[{_ts()}] No files to combine."))
        else:
            post(("log", f"[{_ts()}] Combining {len(md_texts)} file(s)…"))
            chunks = []
            for src, text in md_texts:
                display = src.name
                if name_counts.get(src.name, 1) > 1:
                    try:
                        display = str(src.relative_to(src.parents[1]))
                    except Exception:
                        display = str(src)

                chunk_parts = []
                if job.add_heading:
                    chunk_parts.append(f"# {display}")
                    chunk_parts.append("")
                chunk_parts.append(text.rstrip())
                chunk_parts.append("")
                if job.add_separator:
                    chunk_parts.append("---")
                    chunk_parts.append("")
                chunks.append("\n".join(chunk_parts))

            combined = "\n".join(chunks)

            combine_out = job.output_dir / job.combine_name
            tmp_fd, tmp_path_str = tempfile.mkstemp(
                dir=job.output_dir, suffix=".tmp", prefix="mdtool_"
            )
            tmp_path = Path(tmp_path_str)
            try:
                with os.fdopen(tmp_fd, "w", encoding="utf-8") as f:
                    f.write(combined)

                if tmp_path.stat().st_size == 0:
                    tmp_path.unlink()
                    post(("error", "Combined output was empty – not overwriting."))
                    return

                shutil.move(str(tmp_path), str(combine_out))
                final_size = combine_out.stat().st_size
                post(("log", f"[{_ts()}] Combined file: {combine_out}"))
                post(("log", f"[{_ts()}] Final size: {_fmt_size(final_size)}"))
                stats["combined"] = len(md_texts)
                stats["combine_path"] = str(combine_out)
                stats["combine_size"] = final_size
            except Exception as exc:
                if tmp_path.exists():
                    tmp_path.unlink()
                post(("error", f"Failed to write combined file: {exc}"))
                return

    post(("done", stats))


def _ts():
    return datetime.now().strftime("%H:%M:%S")


def _fmt_size(n):
    if n < 1024:
        return f"{n} B"
    if n < 1024**2:
        return f"{n/1024:.1f} KB"
    return f"{n/1024**2:.1f} MB"


# ─────────────────────────────────────────────────────────────────────────────
# GUI
# ─────────────────────────────────────────────────────────────────────────────

class App:
    COLS = ("Name", "Type", "Size", "Status")

    def __init__(self, root):
        self.root = root
        root.title("ConvertToMD – Markdown Converter & Combiner")
        root.minsize(860, 660)

        self._files = {}
        self._cancel = threading.Event()
        self._worker = None
        self._q = queue.Queue()
        self._settings = load_settings()
        self._last_output_dir = self._settings.get("last_output_dir")

        # Restore saved theme; default to dark
        self._dark = self._settings.get("dark_mode", True)
        ctk.set_appearance_mode("Dark" if self._dark else "Light")
        root.configure(bg=_pick(_BG, self._dark))

        self._build_ui()
        self._poll_queue()

    # ── TTK dark/light styles ────────────────────────────────────────────

    def _apply_ttk_theme(self):
        """Re-apply ttk styles for Treeview, Scrollbar, Progressbar."""
        d = self._dark
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview",
            background=_pick(_CARD, d),
            foreground=_pick(_TEXT, d),
            fieldbackground=_pick(_CARD, d),
            borderwidth=0,
            font=(_FONT, 11),
            rowheight=28,
        )
        style.configure("Treeview.Heading",
            background=_pick(("#e8eaed", "#1a1a1a"), d),
            foreground=_pick(_SUB, d),
            relief="flat",
            font=(_FONT, 9, "bold"),
        )
        style.map("Treeview",
            background=[("selected", _pick(("#bfdbfe", "#1f538d"), d))],
            foreground=[("selected", _pick(("#1e3a8a", "#ffffff"), d))],
        )
        style.map("Treeview.Heading",
            background=[("active", _pick(("#e8eaed", "#1a1a1a"), d))],
        )
        style.configure("Vertical.TScrollbar",
            background=_pick(("#d1d5db", "#3a3a3a"), d),
            troughcolor=_pick(_CARD, d),
            borderwidth=0,
            arrowcolor=_pick(_SUB, d),
            relief="flat",
        )
        style.configure("TProgressbar",
            background=_pick(_ACCENT, d),
            troughcolor=_pick(_CARD2, d),
            borderwidth=0,
            thickness=6,
        )

    # ── Build the UI ─────────────────────────────────────────────────────

    def _build_ui(self):
        root = self.root
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)

        self._apply_ttk_theme()

        # ── Main container ───────────────────────────────────────────────
        main = ctk.CTkFrame(root, fg_color=_BG, corner_radius=0)
        main.grid(row=0, column=0, sticky="nsew", padx=16, pady=16)
        main.columnconfigure(0, weight=1)
        main.rowconfigure(2, weight=2)   # file list
        main.rowconfigure(6, weight=1)   # log

        # ── Drop zone ────────────────────────────────────────────────────
        drop_outer = ctk.CTkFrame(
            main, fg_color=_CARD, corner_radius=10,
            border_width=1, border_color=_BORDER,
        )
        drop_outer.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        drop_outer.columnconfigure(0, weight=1)

        drop_text = (
            "⬇   Drop files or folders here"
            if DND else
            "Add files using the buttons below"
        )
        self._drop_lbl = ctk.CTkLabel(
            drop_outer, text=drop_text,
            font=ctk.CTkFont(_FONT, 15),
            text_color=_SUB, height=70,
        )
        self._drop_lbl.grid(row=0, column=0, sticky="ew", padx=16, pady=10)

        if DND:
            self._drop_lbl.drop_target_register(DND_FILES)
            self._drop_lbl.dnd_bind("<<Drop>>", self._on_drop)

        # ── Toolbar ──────────────────────────────────────────────────────
        toolbar = ctk.CTkFrame(main, fg_color="transparent")
        toolbar.grid(row=1, column=0, sticky="ew", pady=(0, 8))

        _btn = dict(
            height=38, corner_radius=6,
            fg_color=_CARD2, hover_color=("#d5d8dd", "#444444"),
            text_color=_TEXT, font=ctk.CTkFont(_FONT, 14),
        )
        ctk.CTkButton(toolbar, text="+ Add Files",
                      command=self._add_files, **_btn).pack(side="left", padx=(0, 6))
        ctk.CTkButton(toolbar, text="+ Add Folder",
                      command=self._add_folder, **_btn).pack(side="left", padx=(0, 6))
        ctk.CTkButton(toolbar, text="Remove Selected",
                      command=self._remove_selected, **_btn).pack(side="left", padx=(0, 6))
        ctk.CTkButton(toolbar, text="Clear All",
                      command=self._clear_all, **_btn).pack(side="left")

        # Theme toggle — right-aligned in the toolbar
        self._theme_btn = ctk.CTkButton(
            toolbar,
            text="☀  Light" if self._dark else "🌙  Dark",
            command=self._toggle_theme,
            height=38, width=105, corner_radius=6,
            fg_color=_CARD2, hover_color=("#d5d8dd", "#444444"),
            text_color=_TEXT, font=ctk.CTkFont(_FONT, 14),
        )
        self._theme_btn.pack(side="right")

        # ── File list (Treeview) ─────────────────────────────────────────
        list_card = ctk.CTkFrame(main, fg_color=_CARD, corner_radius=10)
        list_card.grid(row=2, column=0, sticky="nsew", pady=(0, 8))
        list_card.columnconfigure(0, weight=1)
        list_card.rowconfigure(0, weight=1)

        self._tree = ttk.Treeview(
            list_card, columns=self.COLS, show="headings", selectmode="extended",
        )
        for col in self.COLS:
            self._tree.heading(col, text=col)
        self._tree.column("Name",   width=300)
        self._tree.column("Type",   width=60,  anchor="center")
        self._tree.column("Size",   width=80,  anchor="e")
        self._tree.column("Status", width=90,  anchor="center")

        vsb = ttk.Scrollbar(list_card, orient="vertical",
                             command=self._tree.yview)
        self._tree.configure(yscrollcommand=vsb.set)
        self._tree.grid(row=0, column=0, sticky="nsew", padx=(8, 0), pady=8)
        vsb.grid(row=0, column=1, sticky="ns", padx=(0, 4), pady=8)

        self._tree.tag_configure("Done",    foreground=_pick(_OK, self._dark))
        self._tree.tag_configure("Failed",  foreground=_pick(_ERR, self._dark))
        self._tree.tag_configure("Skipped", foreground=_pick(_SUB, self._dark))

        # ── Options row ──────────────────────────────────────────────────
        opts = ctk.CTkFrame(main, fg_color="transparent")
        opts.grid(row=3, column=0, sticky="ew", pady=(0, 8))
        opts.columnconfigure(1, weight=1)

        # Mode card
        mode_card = ctk.CTkFrame(opts, fg_color=_CARD, corner_radius=10)
        mode_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        ctk.CTkLabel(mode_card, text="MODE",
                     font=ctk.CTkFont(_FONT, 14, weight="bold"),
                     text_color=_SUB).pack(anchor="w", padx=14, pady=(12, 4))

        self._mode = tk.StringVar(value="both")
        for val, label in [("convert", "Convert only"),
                            ("combine", "Combine only"),
                            ("both",    "Convert + Combine")]:
            ctk.CTkRadioButton(
                mode_card, text=label, variable=self._mode, value=val,
                command=self._update_option_state,
                font=ctk.CTkFont(_FONT, 14), text_color=_TEXT,
            ).pack(anchor="w", padx=14, pady=2)
        ctk.CTkFrame(mode_card, height=10, fg_color="transparent").pack()

        # Combine options card
        comb_card = ctk.CTkFrame(opts, fg_color=_CARD, corner_radius=10)
        comb_card.grid(row=0, column=1, sticky="nsew", padx=(0, 8))
        comb_card.columnconfigure(1, weight=1)

        ctk.CTkLabel(comb_card, text="COMBINE OPTIONS",
                     font=ctk.CTkFont(_FONT, 14, weight="bold"),
                     text_color=_SUB).grid(
            row=0, column=0, columnspan=2, sticky="w", padx=14, pady=(12, 6))

        ctk.CTkLabel(comb_card, text="Output file",
                     font=ctk.CTkFont(_FONT, 14), text_color=_TEXT).grid(
            row=1, column=0, sticky="w", padx=14, pady=3)
        self._combine_name = tk.StringVar(value="Combined.md")
        ctk.CTkEntry(comb_card, textvariable=self._combine_name, width=155,
                     font=ctk.CTkFont(_FONT, 15),
                     fg_color=_CARD2, border_color=_BORDER,
                     text_color=_TEXT).grid(
            row=1, column=1, sticky="w", padx=(4, 14), pady=3)

        ctk.CTkLabel(comb_card, text="Sort",
                     font=ctk.CTkFont(_FONT, 14), text_color=_TEXT).grid(
            row=2, column=0, sticky="w", padx=14, pady=3)
        self._sort = tk.StringVar(value="listed")
        ctk.CTkComboBox(comb_card, variable=self._sort,
                        values=["listed", "name", "path"], width=130,
                        font=ctk.CTkFont(_FONT, 15),
                        fg_color=_CARD2, border_color=_BORDER,
                        text_color=_TEXT, state="readonly").grid(
            row=2, column=1, sticky="w", padx=(4, 14), pady=3)

        self._add_heading   = tk.BooleanVar(value=True)
        self._add_separator = tk.BooleanVar(value=True)
        ctk.CTkCheckBox(comb_card, text="Add filename heading",
                        variable=self._add_heading,
                        font=ctk.CTkFont(_FONT, 14), text_color=_TEXT).grid(
            row=3, column=0, columnspan=2, sticky="w", padx=14, pady=2)
        ctk.CTkCheckBox(comb_card, text="Add --- separator",
                        variable=self._add_separator,
                        font=ctk.CTkFont(_FONT, 14), text_color=_TEXT).grid(
            row=4, column=0, columnspan=2, sticky="w", padx=14, pady=(2, 12))

        # Convert options card
        conv_card = ctk.CTkFrame(opts, fg_color=_CARD, corner_radius=10)
        conv_card.grid(row=0, column=2, sticky="nsew")

        ctk.CTkLabel(conv_card, text="CONVERT OPTIONS",
                     font=ctk.CTkFont(_FONT, 14, weight="bold"),
                     text_color=_SUB).pack(anchor="w", padx=14, pady=(12, 6))

        self._save_individual = tk.BooleanVar(value=True)
        self._overwrite       = tk.BooleanVar(value=False)
        ctk.CTkCheckBox(conv_card, text="Save files individually",
                        variable=self._save_individual,
                        font=ctk.CTkFont(_FONT, 14), text_color=_TEXT).pack(
            anchor="w", padx=14, pady=2)
        ctk.CTkCheckBox(conv_card, text="Overwrite existing",
                        variable=self._overwrite,
                        font=ctk.CTkFont(_FONT, 14), text_color=_TEXT).pack(
            anchor="w", padx=14, pady=(2, 12))

        # ── Output folder ─────────────────────────────────────────────────
        out_card = ctk.CTkFrame(main, fg_color=_CARD, corner_radius=10)
        out_card.grid(row=4, column=0, sticky="ew", pady=(0, 8))
        out_card.columnconfigure(1, weight=1)

        ctk.CTkLabel(out_card, text="Output Folder",
                     font=ctk.CTkFont(_FONT, 14, weight="bold"),
                     text_color=_TEXT).grid(
            row=0, column=0, sticky="w", padx=14, pady=10)

        saved_out = self._settings.get("last_output_dir", "")
        self._out_var = tk.StringVar(
            value=saved_out if saved_out else "(auto – next to first input)"
        )
        ctk.CTkEntry(out_card, textvariable=self._out_var,
                     font=ctk.CTkFont(_FONT, 15),
                     fg_color=_CARD2, border_color=_BORDER,
                     text_color=_TEXT).grid(
            row=0, column=1, sticky="ew", padx=(0, 8), pady=10)
        ctk.CTkButton(out_card, text="Browse…", command=self._pick_output,
                      height=38, width=105, corner_radius=6,
                      fg_color=_CARD2, hover_color=("#d5d8dd", "#444444"),
                      text_color=_TEXT, font=ctk.CTkFont(_FONT, 14)).grid(
            row=0, column=2, padx=(0, 14), pady=10)

        # ── Action bar ────────────────────────────────────────────────────
        action = ctk.CTkFrame(main, fg_color="transparent")
        action.grid(row=5, column=0, sticky="ew", pady=(0, 8))

        self._progress = ttk.Progressbar(
            action, mode="determinate", length=190, style="TProgressbar",
        )
        self._progress.pack(side="left", padx=(0, 14))

        self._start_btn = ctk.CTkButton(
            action, text="▶  Start", command=self._start,
            height=42, width=125, corner_radius=8,
            fg_color=_ACCENT, hover_color=_ACCHOV,
            text_color="#ffffff", font=ctk.CTkFont(_FONT, 16, weight="bold"),
        )
        self._start_btn.pack(side="left", padx=(0, 6))

        self._cancel_btn = ctk.CTkButton(
            action, text="■  Cancel", command=self._cancel_run,
            height=42, width=112, corner_radius=8,
            fg_color=_CARD2, hover_color=("#d5d8dd", "#444444"),
            text_color=_TEXT, font=ctk.CTkFont(_FONT, 14),
            state="disabled",
        )
        self._cancel_btn.pack(side="left", padx=(0, 6))

        self._open_btn = ctk.CTkButton(
            action, text="📂  Open Output", command=self._open_output_folder,
            height=42, width=155, corner_radius=8,
            fg_color=_CARD2, hover_color=("#d5d8dd", "#444444"),
            text_color=_TEXT, font=ctk.CTkFont(_FONT, 14),
            state="disabled",
        )
        self._open_btn.pack(side="left")

        # ── Log ──────────────────────────────────────────────────────────
        log_card = ctk.CTkFrame(main, fg_color=_CARD, corner_radius=10)
        log_card.grid(row=6, column=0, sticky="nsew")
        log_card.columnconfigure(0, weight=1)
        log_card.rowconfigure(1, weight=1)

        ctk.CTkLabel(log_card, text="LOG",
                     font=ctk.CTkFont(_FONT, 14, weight="bold"),
                     text_color=_SUB).grid(
            row=0, column=0, sticky="w", padx=14, pady=(10, 0))

        self._log = ctk.CTkTextbox(
            log_card,
            font=ctk.CTkFont("Consolas", 11),
            fg_color=("#f8f9fa", "#1a1a1a"),
            text_color=("#333333", "#cccccc"),
            wrap="word",
            corner_radius=6,
            state="disabled",
        )
        self._log.grid(row=1, column=0, sticky="nsew", padx=8, pady=(4, 8))

    # ── Theme toggle ─────────────────────────────────────────────────────

    def _toggle_theme(self):
        self._dark = not self._dark
        ctk.set_appearance_mode("Dark" if self._dark else "Light")
        self.root.configure(bg=_pick(_BG, self._dark))
        self._apply_ttk_theme()

        # Update tag colours (Treeview tags don't follow ctk)
        self._tree.tag_configure("Done",    foreground=_pick(_OK,  self._dark))
        self._tree.tag_configure("Failed",  foreground=_pick(_ERR, self._dark))
        self._tree.tag_configure("Skipped", foreground=_pick(_SUB, self._dark))

        # Update button label to show the opposite mode
        self._theme_btn.configure(
            text="☀  Light" if self._dark else "🌙  Dark"
        )

        # Save preference
        self._settings["dark_mode"] = self._dark
        save_settings(self._settings)

    # ── File management ──────────────────────────────────────────────────

    def _on_drop(self, event):
        paths = self._parse_dnd_paths(event.data)
        for p in paths:
            self._add_path(Path(p))

    def _parse_dnd_paths(self, raw: str):
        """Parse the DnD path string that tkinterdnd2 gives (handles spaces in paths)."""
        paths = []
        raw = raw.strip()
        while raw:
            if raw.startswith("{"):
                end = raw.index("}")
                paths.append(raw[1:end])
                raw = raw[end+1:].strip()
            else:
                parts = raw.split(None, 1)
                paths.append(parts[0])
                raw = parts[1].strip() if len(parts) > 1 else ""
        return paths

    def _add_files(self):
        exts = " ".join(f"*{e}" for e in sorted(ALL_EXT))
        paths = filedialog.askopenfilenames(
            title="Add files",
            filetypes=[("Supported files", exts), ("All files", "*.*")]
        )
        for p in paths:
            self._add_path(Path(p))

    def _add_folder(self):
        folder = filedialog.askdirectory(title="Add folder")
        if folder:
            self._add_path(Path(folder))

    def _add_path(self, p: Path):
        if p.is_dir():
            for child in sorted(p.rglob("*")):
                if child.is_file() and child.suffix.lower() in ALL_EXT:
                    self._add_single_file(child)
        elif p.is_file():
            self._add_single_file(p)

    def _add_single_file(self, p: Path):
        key = str(p.resolve())
        if key in self._files:
            return
        self._files[key] = p
        size_str = _fmt_size(p.stat().st_size) if p.exists() else "?"
        self._tree.insert("", "end", iid=key,
                          values=(p.name,
                                  p.suffix.lstrip(".").upper() or "?",
                                  size_str, "Pending"))

    def _remove_selected(self):
        for iid in self._tree.selection():
            self._tree.delete(iid)
            self._files.pop(iid, None)

    def _clear_all(self):
        self._tree.delete(*self._tree.get_children())
        self._files.clear()

    # ── Output folder ────────────────────────────────────────────────────

    def _pick_output(self):
        folder = filedialog.askdirectory(title="Choose output folder",
                                          initialdir=self._last_output_dir)
        if folder:
            self._out_var.set(folder)
            self._last_output_dir = folder
            self._settings["last_output_dir"] = folder
            save_settings(self._settings)

    def _resolve_output_dir(self) -> Path:
        val = self._out_var.get().strip()
        if val and val != "(auto – next to first input)" and Path(val).is_absolute():
            return Path(val)
        if self._files:
            first = next(iter(self._files.values()))
            return first.parent / "output"
        return Path.cwd() / "output"

    def _update_option_state(self):
        pass

    # ── Run logic ────────────────────────────────────────────────────────

    def _start(self):
        if not self._files:
            messagebox.showwarning("No files", "Please add at least one file.")
            return

        for iid in self._tree.get_children():
            self._tree.set(iid, "Status", "Pending")

        job = ProcessingJob(
            files=list(self._files.values()),
            mode=self._mode.get(),
            output_dir=self._resolve_output_dir(),
            combine_name=self._combine_name.get().strip() or "Combined.md",
            sort_order=self._sort.get(),
            add_heading=self._add_heading.get(),
            add_separator=self._add_separator.get(),
            save_individual=self._save_individual.get(),
            overwrite=self._overwrite.get(),
        )

        self._last_output_dir = str(job.output_dir)
        self._settings["last_output_dir"] = str(job.output_dir)
        save_settings(self._settings)
        self._cancel.clear()
        self._q = queue.Queue()

        self._start_btn.configure(state="disabled")
        self._cancel_btn.configure(state="normal")
        self._open_btn.configure(state="disabled")
        self._log_clear()
        self._log_write(f"Output: {job.output_dir}\n")
        self._progress["value"] = 0

        self._worker = threading.Thread(
            target=run_job, args=(job, self._q, self._cancel), daemon=True
        )
        self._worker.start()

    def _cancel_run(self):
        self._cancel.set()
        self._cancel_btn.configure(state="disabled")

    # ── Queue polling ────────────────────────────────────────────────────

    def _poll_queue(self):
        try:
            while True:
                msg = self._q.get_nowait()
                kind = msg[0]

                if kind == "log":
                    self._log_write(msg[1] + "\n")

                elif kind == "prog":
                    cur, tot = msg[1], msg[2]
                    if tot:
                        self._progress["maximum"] = tot
                        self._progress["value"] = cur

                elif kind == "status":
                    path, status = msg[1], msg[2]
                    key = str(Path(path).resolve())
                    if self._tree.exists(key):
                        self._tree.set(key, "Status", status)
                        self._tree.item(key, tags=(status,))

                elif kind == "done":
                    self._on_done(msg[1])

                elif kind == "error":
                    self._log_write(f"ERROR: {msg[1]}\n")
                    self._reset_buttons()
                    messagebox.showerror("Error", msg[1])

        except queue.Empty:
            pass

        self.root.after(50, self._poll_queue)

    def _on_done(self, stats):
        self._reset_buttons()
        self._open_btn.configure(state="normal")
        self._progress["value"] = self._progress["maximum"]

        lines = [
            "",
            "─── Summary ───────────────────────────────",
            f"  Files processed : {stats['processed']}",
            f"  Converted        : {stats['converted']}",
            f"  Combined         : {stats['combined']}",
            f"  Skipped          : {stats['skipped']}",
            f"  Failed           : {stats['failed']}",
        ]
        if stats.get("combine_path"):
            lines.append(f"  Output file      : {stats['combine_path']}")
            lines.append(f"  Output size      : {_fmt_size(stats['combine_size'])}")
        if stats["failures"]:
            lines.append("  Failed files:")
            for path, reason in stats["failures"]:
                lines.append(f"    {Path(path).name}: {reason}")
        lines.append("────────────────────────────────────────────")
        self._log_write("\n".join(lines) + "\n")

    def _reset_buttons(self):
        self._start_btn.configure(state="normal")
        self._cancel_btn.configure(state="disabled")

    def _open_output_folder(self):
        folder = self._resolve_output_dir()
        if folder.exists():
            os.startfile(str(folder))
        else:
            messagebox.showinfo("Not found", f"Output folder not found:\n{folder}")

    # ── Log helpers ──────────────────────────────────────────────────────

    def _log_write(self, text):
        self._log.configure(state="normal")
        self._log.insert("end", text)
        self._log.see("end")
        self._log.configure(state="disabled")

    def _log_clear(self):
        self._log.configure(state="normal")
        self._log.delete("1.0", "end")
        self._log.configure(state="disabled")


# ─────────────────────────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

def main():
    if DND:
        root = TkinterDnD.Tk()
    else:
        root = tk.Tk()

    # Set app icon – 64×64 blue "M" PNG, generated by Pillow, stored as base64
    try:
        ICON_B64 = (
            "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAACtElEQVR4nO2by27TQBSGf58k"
            "lKTEQaJApUjcVC6iWVEhlURiCxuWCIkdbHgKdix5AV6gr4JNBamgakJbLi3qEoTiXNpcbORK"
            "QfHEYyPRjuU5/VbRjO3x/3vOnJmJbUDCpaeWB43YXVk2wsoN3YXHGUGcxIdpJFmFzkxqJbGA"
            "C2PNBOYYHJ/+JATmEJhDYA6BOQTmEJhDYA6BOQTmEJhDYE72KC/2+P55vH5xTVpvNVp48qoR"
            "eQ0ygLU3SyjNym/t0ct1fPza+a97/dseFLJ0vYj8qegmK1dnI8UfNaSsJQC5rIG7N4uRx1Rv"
            "m9B6DKguRgusLpagtQG1CIHZTHwPSZ0Bnjcd42YhE3rsnYUzKMxQ5PmpM6D5oxts0ADuSeJc"
            "DI+R62Fzr5duAz5966B74P5TGIjxv7HThdMdptuAwdDDhy0nUFYLGQj99OiHgDhv0GIQtBpB"
            "AxbKeVw4mwuU+YOfnyajzkutAXbIkxS7uxj/rge8a2rSA+pf2tjvi+OAGWlIY6eDVnekhwGD"
            "oYf6dltqQLGQQeVKIVBvNY+/+yudCIkDWnluBpcvnj78vXzLRMbPjzFhk3IDnKmycS+oVcyp"
            "yY+tWw+ob7fRH7ihA58Y//7k6Xf7ePO/cgMOBi7WhDW8v/KbK+Vwo5xXnv8TWQzZgrBzZg7P"
            "HszDEN5TUZH/EzHAChH2/OH8VPyryP+JGPB+08FwFFzeiais/f/Hzy1ET/8oN6PXd2L08VekvsQ0"
            "RK0bg2w3NDbBj8ruq/J+YAaufncONjjC29nr42RrobUBnf4T178FdoiTyf6L/DNkSoSrzf6IG"
            "WBIDbIX5f4xx8poccwjMITCHwBwCcwjMITCHwBwCcwjMITCHwBySfVHJgd2VZeOkByDiu1qd"
            "GWsmsYADk1pJVqErokZDdqBuO0Wyh/sHgLzu3jFW8CwAAAAASUVORK5CYII="
        )
        _img = tk.PhotoImage(data=ICON_B64)
        root.iconphoto(True, _img)
    except Exception:
        pass

    app = App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
