from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json
import re

project = Path(__file__).resolve().parent
workspace = project.parent
pptx = project / "happiness_presentation" / "happiness_presentation.pptx"
notebook = project / "world_happiness_analysis.ipynb"
archive = workspace / "happiness_project_submission.zip"

assert pptx.is_file() and pptx.stat().st_size > 0, "PPTX is missing"
with ZipFile(pptx) as z:
    assert z.testzip() is None, "PPTX package is corrupt"
    slides = [n for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
    assert len(slides) == 10, f"Expected 10 slides, found {len(slides)}"
    notes = [n for n in z.namelist() if re.fullmatch(r"ppt/notesSlides/notesSlide\d+\.xml", n)]
    assert len(notes) == 10, f"Expected 10 speaker-note pages, found {len(notes)}"

nb = json.loads(notebook.read_text(encoding="utf-8"))
code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
assert code_cells and all(c.get("execution_count") is not None for c in code_cells), "Unexecuted code cell"
errors = [o for c in code_cells for o in c.get("outputs", []) if o.get("output_type") == "error"]
assert not errors, f"Notebook has {len(errors)} error outputs"

files = [project / n for n in ["README.md", "requirements.txt", "world_happiness_analysis.ipynb", "metrics.json", "speaker_notes_ukrainian.md"]]
files.append(pptx)
files.extend(sorted((project / "data").rglob("*.csv")))
files.extend(sorted((project / "figures").glob("*.png")))
assert len(list((project / "figures").glob("*.png"))) == 13, "Expected 13 charts"
assert all(p.is_file() for p in files), "A required project file is missing"

with ZipFile(archive, "w", ZIP_DEFLATED) as z:
    for p in files:
        z.write(p, Path("happiness_project") / p.relative_to(project))
with ZipFile(archive) as z:
    assert z.testzip() is None, "Submission ZIP is corrupt"
    archived_pngs = [n for n in z.namelist() if n.startswith("happiness_project/figures/") and n.endswith(".png")]
    assert len(archived_pngs) == 13, "ZIP chart count mismatch"

print(f"PPTX: {pptx} ({pptx.stat().st_size:,} bytes, {len(slides)} slides)")
print(f"Notebook: {len(code_cells)} executed code cells, 0 errors")
print(f"ZIP: {archive} ({archive.stat().st_size:,} bytes, {len(files)} files, 13 charts)")
