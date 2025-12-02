# Auto BBS Generator (Image → CAD → Excel)
PyQt5 desktop app that reads structural drawings (as images), detects bars with OpenCV, and generates a BBS (Excel) + DXF.

## Quick Start (Windows)
1) Double-click `run_app.bat` (installs dependencies then runs the app).
2) In the app, open `samples/beam_sample.png`.
3) Click **Run Detection** → see preview.
4) Go to **Export** tab → export Excel/DXF (files saved under `outputs/`).

## Build .exe
- Double-click `build_exe.bat`. The exe will be in `dist/AutoBBS_Generator.exe`.

## Notes
- PDF support: convert PDFs to images for now.
- OCR (text read) is optional; enable `pytesseract` if you have Tesseract installed.
- This is a rule-based starter; for production, replace with model-based parsing (YOLOv8 + OCR) and add member classifiers (Beam/Column/Slab/Footing).
