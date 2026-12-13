"""Screenshots the real app window using demo files. Only the app's own window is captured."""
import ctypes
import shutil
import sys
from ctypes import wintypes
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import main  # noqa: E402

main.load_settings = lambda: {"dark_mode": True}
main.save_settings = lambda *_: None

DEMO = Path(r"C:\Users\Public\ReelDemo")
SHOTS = Path(__file__).parent / "public" / "shots"
FILES = ["scanned.pdf", "slides.pptx", "document.docx", "notes.txt", "spreadsheet.xlsx"]


def grab(root, name):
    user32, gdi32 = ctypes.windll.user32, ctypes.windll.gdi32
    for fn in (user32.GetWindowDC, gdi32.CreateCompatibleDC, gdi32.CreateCompatibleBitmap,
               gdi32.SelectObject, user32.GetParent):
        fn.restype = ctypes.c_void_p
    root.update()
    hwnd = ctypes.c_void_p(user32.GetParent(ctypes.c_void_p(root.winfo_id())))
    r = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    w, h = r.right - r.left, r.bottom - r.top
    wdc = ctypes.c_void_p(user32.GetWindowDC(hwnd))
    mdc = ctypes.c_void_p(gdi32.CreateCompatibleDC(wdc))
    bmp = ctypes.c_void_p(gdi32.CreateCompatibleBitmap(wdc, w, h))
    gdi32.SelectObject(mdc, bmp)
    user32.PrintWindow(hwnd, mdc, 2)
    header = (ctypes.c_uint32 * 10)(40, w, ctypes.c_uint32(-h).value, (32 << 16) | 1)
    buf = ctypes.create_string_buffer(w * h * 4)
    gdi32.GetDIBits(mdc, bmp, 0, h, buf, header, 0)
    Image.frombuffer("RGB", (w, h), buf, "raw", "BGRX", 0, 1).save(SHOTS / f"{name}.png")
    gdi32.DeleteObject(bmp)
    gdi32.DeleteDC(mdc)
    user32.ReleaseDC(hwnd, wdc)
    print(name, w, h)


def run():
    DEMO.mkdir(exist_ok=True)
    SHOTS.mkdir(parents=True, exist_ok=True)
    for f in FILES:
        shutil.copy(ROOT / "test_inputs" / f, DEMO / f)

    main._enable_dpi_awareness()
    root = main.TkinterDnD.Tk() if main.DND else main.tk.Tk()
    app = main.App(root)
    root.attributes("-topmost", True)

    def queued():
        for f in FILES:
            app._add_path(DEMO / f)
        app._mode.set("both")
        app._update_option_state()
        app._out_var.set(str(DEMO / "output"))
        app._combine_name.set("Combined.md")
        app._overwrite.set(True)
        root.after(900, lambda: (grab(root, "queued"), app._start(), root.after(300, wait)))

    def wait():
        if app._worker.is_alive():
            root.after(200, wait)
        else:
            root.after(1500, lambda: (grab(root, "done"), root.destroy()))

    root.after(1200, lambda: (grab(root, "empty"), queued()))
    root.mainloop()


if __name__ == "__main__":
    run()
