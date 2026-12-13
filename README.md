# Convert to MD – Markdown Converter & Combiner

A Windows desktop app that converts files to Markdown and/or combines Markdown files into one master file.

## Download

**[Download Convert to MD for Windows](https://github.com/sabarinaths17/win-md-converter-and-combiner/releases/download/v1.1.2/ConvertToMD-Setup-1.1.2.exe)** (about 99 MB)

Run the setup file. The app is not code-signed, so Windows may show a warning: click **More info**, then **Run anyway**. Newer versions are on the [releases page](https://github.com/sabarinaths17/win-md-converter-and-combiner/releases/latest).

---

## Features

| Supported input formats | `.md` `.docx` `.pptx` `.pdf` `.xlsx` `.csv` `.txt` `.html` |
|---|---|

### Three modes

| Mode | What it does |
|---|---|
| **Convert only** | Each non-`.md` file becomes its own `.md` file |
| **Combine only** | All `.md` files are merged into one master `.md` |
| **Convert + Combine** | Convert non-`.md` files to Markdown, then merge everything |

---

## How to use

1. **Add files** — drag & drop files/folders onto the drop zone, or use the *Add Files…* / *Add Folder…* buttons. Folders are scanned recursively.
2. **Choose a mode** — pick Convert only, Combine only, or Convert + Combine.
3. **Set output folder** — defaults to an `output/` folder next to your first input file. Click *Browse…* to change it.
4. **Combine options** (when combining):
   - *Output file* — name of the combined file (default `Combined.md`)
   - *Sort* — sort files by name, by full path, or keep the order you added them
   - *Add filename heading* — inserts `# filename` before each file's content (default: on)
   - *Add `---` separator* — inserts a horizontal rule between files (default: on)
5. **Convert options**:
   - *Save converted files individually* — saves each conversion as a separate `.md` (default: on)
   - *Overwrite existing files* — if off, adds a number suffix instead of overwriting (default: off)
6. Click **▶ Start**.
7. Watch the file list and log for live progress.
8. Click **📂 Open Output Folder** when done.

---

## Safety rules

- Empty or whitespace-only files are **Skipped** and never written.
- The output file and anything inside the output folder are **excluded from inputs** automatically (so a previous `Combined.md` is never re-combined into itself).
- The combined file is written to a temp file first, size-verified, then moved atomically — an existing good output is never replaced with an empty file.
- Duplicate filenames from different subfolders show their relative paths in headings.
- One bad file never stops the whole batch.

---

## Building from source

Requirements: Windows, Python 3.9–3.12 (or `uv` installed).

```
build.bat
```

This creates a venv, installs dependencies, and produces `dist\Convert to MD.exe`.

The exe is ~105 MB because it bundles Python + all conversion libraries.

---

## Rebuilding after changes

Just re-run `build.bat` — it reuses the venv.

---

## File structure

```
main.py              # entire app (one file)
requirements.txt     # pip dependencies
build.bat            # build script
README.md            # this file
dist/
  Convert to MD.exe         # portable executable
test_inputs/         # sample files (after running create_test_files.py)
test_outputs/        # test results
```
