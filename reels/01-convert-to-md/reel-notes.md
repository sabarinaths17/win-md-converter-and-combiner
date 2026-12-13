# Reel notes: Convert to MD

Sources: CLAUDE.md, README.md, git log (6 to 12 Dec 2026), main.py.

## Problem
One PDF can eat your AI usage limit.

Why: Claude reads each PDF page as extracted text and as an image.
Source: https://platform.claude.com/docs/en/build-with-claude/pdf-support (checked 13 Dec 2026).
Markdown is text only, so the image cost goes away. Charts and layout are lost. No saving has been measured yet.

## Required (reconstructed from the project description, no original brief exists)
1. Convert documents to Markdown
2. Combine them into one file
3. Run as a Windows app

## Obstacles (ranked by drama)
1. What broke: scanned PDFs came out as "Skipped".
   Evidence: commit 0225abd message; CLAUDE.md "Skipped for a PDF used to mean no text layer".
   Workaround tried: none recorded.
   What actually fixed it: offline Windows OCR, PyMuPDF renders the pages.
2. What broke: saving into the same folder as the source files excluded those files.
   Evidence: CLAUDE.md "Input file filtering (critical)"; main.py, "Resolve & filter input files".
   Workaround tried: none recorded.
   What actually fixed it: exclude only the files this run would write.
3. What broke: blurry text on scaled screens (optional, not in the main script).
   Evidence: commit b491d1b.
   What actually fixed it: DPI awareness before the window is created.

## My additions
1. Offline OCR for scans, screenshots and pictures inside documents (obstacle 1)
2. Safe output filtering, never writes empty files (obstacle 2)
3. Fully offline app with a real installer and dark mode (gap: usable by other people)

## Result
Drop files, press Start, get one Markdown file. Scans included.

## Pitch
Turn heavy files into clean Markdown before you give them to AI, without uploading anything to convert them.

## Numbers (real only)
- Version 1.1.2
- About 99 MB exe, about 94 MB installer
- File types: md, docx, pptx, pdf, xlsx, xls, csv, txt, html, plus images

## Do not show
- The Windows user folder path (contains your username)
- Your real Desktop, documents, browser tabs, notifications
- Email address
- The GitHub repo page (the repo is private)

## Honest limitations
- Windows only
- A picture with no text in it cannot be described
- I found no code signing step, so Windows may warn people who install it
