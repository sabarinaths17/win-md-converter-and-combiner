"""
Headless test: exercises run_job() for all three modes without opening the GUI.
Run: venv/Scripts/python.exe test_logic.py
"""

import queue
import threading
import sys
from pathlib import Path

# Add project root to path so we can import main
sys.path.insert(0, str(Path(__file__).parent))
from main import ProcessingJob, run_job, _fmt_size

ROOT       = Path(__file__).parent
INPUTS_DIR = ROOT / "test_inputs"
OUT_BASE   = ROOT / "test_outputs"

def drain(q: queue.Queue, cancel: threading.Event, label: str):
    """Run job synchronously (in-thread) and collect all messages."""
    msgs = []
    # Run the job in the same thread for simplicity
    run_job_thread = threading.Thread(
        target=run_job,
        args=(job, q, cancel),
        daemon=True
    )
    run_job_thread.start()
    run_job_thread.join(timeout=120)

    done_stats = None
    error_msg  = None
    while not q.empty():
        msg = q.get_nowait()
        kind = msg[0]
        if kind == "log":
            print(f"  LOG: {msg[1]}")
        elif kind == "done":
            done_stats = msg[1]
        elif kind == "error":
            error_msg = msg[1]
    return done_stats, error_msg


def collect_all_files(folder: Path):
    return [p for p in folder.rglob("*") if p.is_file()
            and p.suffix.lower() in {".md", ".pptx", ".docx", ".pdf",
                                      ".xlsx", ".csv", ".txt", ".html"}]


print("=" * 60)
print("TEST 1 – Convert + Combine (all three modes = 'both')")
print("=" * 60)
out1 = OUT_BASE / "test1_both"
out1.mkdir(parents=True, exist_ok=True)

files = collect_all_files(INPUTS_DIR)
job = ProcessingJob(
    files=files, mode="both",
    output_dir=out1,
    combine_name="Combined.md",
    sort_order="name",
    add_heading=True, add_separator=True,
    save_individual=True, overwrite=True,
)
q  = queue.Queue()
cancel = threading.Event()
stats, err = drain(q, cancel, "test1")
if err:
    print(f"  ERROR: {err}")
else:
    combined = out1 / "Combined.md"
    print(f"\n  stats  : {stats}")
    print(f"  combined exists: {combined.exists()}")
    if combined.exists():
        text = combined.read_text(encoding="utf-8")
        h_count   = text.count("\n# ")
        sep_count = text.count("\n---\n")
        print(f"  combined size : {_fmt_size(combined.stat().st_size)}")
        print(f"  headings (#)  : {h_count}")
        print(f"  separators ---: {sep_count}")
        print(f"  first 300 chars:\n{text[:300]}")
    print(f"\n  individual .md files in output:")
    for p in sorted(out1.glob("*.md")):
        print(f"    {p.name}  ({_fmt_size(p.stat().st_size)})")


print()
print("=" * 60)
print("TEST 2 – Combine only (.md files only)")
print("=" * 60)
out2 = OUT_BASE / "test2_combine"
out2.mkdir(parents=True, exist_ok=True)

md_files = [p for p in INPUTS_DIR.rglob("*.md")]
job = ProcessingJob(
    files=md_files, mode="combine",
    output_dir=out2,
    combine_name="CombinedOnly.md",
    sort_order="listed",
    add_heading=True, add_separator=True,
    save_individual=False, overwrite=True,
)
q = queue.Queue(); cancel = threading.Event()
stats, err = drain(q, cancel, "test2")
if err:
    print(f"  ERROR: {err}")
else:
    print(f"  stats: {stats}")
    combined = out2 / "CombinedOnly.md"
    if combined.exists():
        print(f"  combined size: {_fmt_size(combined.stat().st_size)}")


print()
print("=" * 60)
print("TEST 3 – Convert only (non-md files)")
print("=" * 60)
out3 = OUT_BASE / "test3_convert"
out3.mkdir(parents=True, exist_ok=True)

non_md = [p for p in INPUTS_DIR.rglob("*")
          if p.is_file() and p.suffix.lower() != ".md"
          and p.suffix.lower() in {".pptx", ".docx", ".pdf",
                                    ".xlsx", ".csv", ".txt", ".html"}]
job = ProcessingJob(
    files=non_md, mode="convert",
    output_dir=out3,
    combine_name="Combined.md",
    sort_order="name",
    add_heading=False, add_separator=False,
    save_individual=True, overwrite=True,
)
q = queue.Queue(); cancel = threading.Event()
stats, err = drain(q, cancel, "test3")
if err:
    print(f"  ERROR: {err}")
else:
    print(f"  stats: {stats}")
    for p in sorted(out3.glob("*.md")):
        print(f"    {p.name}  ({_fmt_size(p.stat().st_size)})")


print()
print("=" * 60)
print("TEST 4 – Empty input safety check")
print("=" * 60)
out4 = OUT_BASE / "test4_empty"
out4.mkdir(parents=True, exist_ok=True)
# Only pass the empty .md file
empty_md = INPUTS_DIR / "empty.md"
job = ProcessingJob(
    files=[empty_md], mode="both",
    output_dir=out4,
    combine_name="Should_Not_Create.md",
    sort_order="listed",
    add_heading=True, add_separator=True,
    save_individual=True, overwrite=True,
)
q = queue.Queue(); cancel = threading.Event()
stats, err = drain(q, cancel, "test4")
combined4 = out4 / "Should_Not_Create.md"
print(f"  error  : {err}")
print(f"  stats  : {stats}")
print(f"  combined NOT created (safety): {not combined4.exists()}")


print()
print("=" * 60)
print("TEST 5 – Duplicate filename detection")
print("=" * 60)
out5 = OUT_BASE / "test5_dup"
out5.mkdir(parents=True, exist_ok=True)
dup_files = [
    INPUTS_DIR / "hello.md",
    INPUTS_DIR / "subfolder" / "hello.md",
]
job = ProcessingJob(
    files=dup_files, mode="combine",
    output_dir=out5,
    combine_name="Dup.md",
    sort_order="listed",
    add_heading=True, add_separator=True,
    save_individual=False, overwrite=True,
)
q = queue.Queue(); cancel = threading.Event()
stats, err = drain(q, cancel, "test5")
combined5 = out5 / "Dup.md"
if err:
    print(f"  error: {err}")
elif combined5.exists():
    text = combined5.read_text(encoding="utf-8")
    print(f"  combined size: {_fmt_size(combined5.stat().st_size)}")
    print(f"  headings count: {text.count(chr(10)+'# ')}")
    print(f"  content:\n{text}")

print()
print("All tests complete.")
