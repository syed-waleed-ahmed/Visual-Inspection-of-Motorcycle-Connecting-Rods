"""CI checks for Final_Project_Computer_Vision.ipynb.

The notebook was written for Google Colab: it imports google.colab and mounts
Google Drive to find the images. Those lines cannot run in CI, so this script
skips them and nothing else.

    python .github/scripts/notebook_ci.py check
        - the notebook is valid nbformat
        - every image filename it references exists in ispezione-bielle-immagini/
          with exactly that case
        - every code cell parses, and the code cells together are pyflakes-clean

    python .github/scripts/notebook_ci.py run
        Runs the code cells in order with the Colab/Drive lines skipped and the
        image folder pointed at ispezione-bielle-immagini/, then checks that every
        referenced image was loaded. Matplotlib uses the Agg backend.
"""

import ast
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
NOTEBOOK = REPO / "Final_Project_Computer_Vision.ipynb"
IMAGE_DIR = REPO / "ispezione-bielle-immagini"

# Lines that only work on Colab. They are replaced by `pass` (same indent).
COLAB_ONLY = [
    re.compile(r"^\s*from\s+google\.colab\b.*$"),
    re.compile(r"^\s*import\s+google\.colab\b.*$"),
    re.compile(r"^\s*drive\.mount\(.*$"),
]
# The Drive image folder; in `run` mode it is pointed at the repo folder.
DRIVE_FOLDER = re.compile(r"^(\s*)folder_path\s*=\s*[\"']/content/drive/.*$")
IMAGE_NAME = re.compile(r"[\w.-]+\.(?:bmp|png|jpe?g|tiff?)\b", re.IGNORECASE)

# pyflakes findings already in the notebook, listed in the log but not failed
# on, so the notebook itself is left as it is. Any other finding fails.
# (message type, name): how many are allowed
KNOWN_PYFLAKES = {
    # `stats = ...` is assigned and never read in image_inspection() and
    # image_inspection_with_distractors(). Harmless dead code.
    ("UnusedVariable", "stats"): 2,
    # The last code cell redefines it on purpose (area filter for the third
    # task). The first definition is used at run time through
    # image_blobs_analysis(), which pyflakes does not count as a use.
    ("RedefinedWhileUnused", "connected_componentets_analysis"): 1,
}


def load_notebook():
    import nbformat

    return nbformat.read(str(NOTEBOOK), as_version=4)


def code_cells(nb):
    """(cell index, source) for every code cell, in notebook order."""
    return [(i, c.source) for i, c in enumerate(nb.cells) if c.cell_type == "code"]


def strip_colab(source, image_dir=None):
    """Skip the Colab-only lines; with image_dir, also repoint the Drive folder.

    Returns the new source and one log line per changed line.
    """
    out, changed = [], []
    for line in source.splitlines():
        indent = line[: len(line) - len(line.lstrip())]
        if any(p.match(line) for p in COLAB_ONLY):
            out.append(indent + "pass")
            changed.append(f"SKIP {line.strip()}")
        elif image_dir is not None and DRIVE_FOLDER.match(line):
            out.append(f"{indent}folder_path = {str(image_dir)!r}")
            changed.append(f"PATH {line.strip()} -> {image_dir.name}/")
        else:
            out.append(line)
    return "\n".join(out) + "\n", changed


def referenced_images(nb):
    names = []
    for _, src in code_cells(nb):
        for name in IMAGE_NAME.findall(src):
            if name not in names:
                names.append(name)
    return names


def check():
    import nbformat
    from pyflakes import checker

    failures = 0
    nb = load_notebook()

    # 1. nbformat
    try:
        nbformat.validate(nb)
        print(f"OK   {NOTEBOOK.name} is valid nbformat {nb.nbformat}.{nb.nbformat_minor}")
    except nbformat.ValidationError as exc:
        print(f"FAIL {NOTEBOOK.name} is not valid nbformat: {exc.message}")
        failures += 1

    # 2. image filenames, exact case
    on_disk = set(os.listdir(IMAGE_DIR))
    names = referenced_images(nb)
    if not names:
        print("FAIL found no image filenames in the code cells")
        failures += 1
    for name in names:
        if name in on_disk:
            print(f"OK   {IMAGE_DIR.name}/{name}")
        else:
            near = [f for f in on_disk if f.lower() == name.lower()]
            hint = f" (the folder has {near[0]!r})" if near else ""
            print(f"FAIL {IMAGE_DIR.name}/{name} does not exist with that case{hint}")
            failures += 1

    # 3. each code cell parses (Colab-only lines skipped)
    cells = code_cells(nb)
    combined, line_map, parsed = [], [], 0
    for idx, src in cells:
        stripped, changed = strip_colab(src)
        for note in changed:
            print(f"{note[:4]} cell {idx}: {note[5:]}")
        try:
            ast.parse(stripped, filename=f"<cell {idx}>")
        except SyntaxError as exc:
            print(f"FAIL cell {idx} does not parse: line {exc.lineno}: {exc.msg}")
            failures += 1
            continue
        parsed += 1
        for n, line in enumerate(stripped.splitlines(), 1):
            combined.append(line)
            line_map.append((idx, n))
    print(f"{'OK  ' if parsed == len(cells) else 'FAIL'} {parsed} of {len(cells)} code cells parse")

    # 4. pyflakes over the cells in order, as one module (cells share names)
    tree = ast.parse("\n".join(combined) + "\n", filename=NOTEBOOK.name)
    messages = sorted(checker.Checker(tree, filename=NOTEBOOK.name).messages,
                      key=lambda m: m.lineno)
    allowed = dict(KNOWN_PYFLAKES)
    new = 0
    for m in messages:
        idx, n = line_map[m.lineno - 1]
        key = (type(m).__name__, m.message_args[0] if m.message_args else None)
        if allowed.get(key, 0) > 0:
            allowed[key] -= 1
            status = "KNOWN"
        else:
            status, new = "FAIL ", new + 1
        print(f"{status} pyflakes, cell {idx} line {n}: {m.message % m.message_args}")
    failures += new
    if not new:
        print(f"OK   pyflakes: no new findings ({len(messages)} known)")

    return failures


def run():
    import warnings

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    # plt.show() is a no-op with Agg; that is expected here.
    warnings.filterwarnings("ignore", message=".*non-interactive, and thus cannot be shown")

    nb = load_notebook()
    os.chdir(REPO)
    ns = {"__name__": "__main__"}
    for idx, src in code_cells(nb):
        stripped, changed = strip_colab(src, image_dir=IMAGE_DIR)
        for note in changed:
            print(f"{note[:4]} cell {idx}: {note[5:]}")
        print(f"RUN  cell {idx}", flush=True)
        exec(compile(stripped, f"<cell {idx}>", "exec"), ns)
        plt.close("all")

    # Every referenced image must have been loaded by the notebook's own code.
    loaded = {}
    for value in ns.values():
        if isinstance(value, dict):
            for key, item in value.items():
                if isinstance(item, dict) and "original" in item:
                    loaded[key] = item
    failures = 0
    for name in referenced_images(nb):
        item = loaded.get(name)
        if item is None or not isinstance(item.get("original"), np.ndarray):
            print(f"FAIL {name} was not loaded")
            failures += 1
            continue
        blobs = item.get("blobs", {}).get("n_labels")
        found = f", {blobs - 1} blobs" if blobs is not None else ""
        print(f"OK   {name}: {item['original'].shape[1]}x{item['original'].shape[0]}{found}")
    return failures


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("check", "run"):
        sys.exit("usage: notebook_ci.py check|run")
    failed = check() if mode == "check" else run()
    if failed:
        print(f"\n{failed} problem(s) found")
        sys.exit(1)
    print("\nAll good")
