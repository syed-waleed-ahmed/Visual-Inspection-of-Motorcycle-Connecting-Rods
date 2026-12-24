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
        referenced image was loaded, that no rod has a width at the barycentre of a
        few pixels, and that get_width_barycenter measures a bar of known width
        correctly at every angle. Matplotlib uses the Agg backend.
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
    for m in messages:
        idx, n = line_map[m.lineno - 1]
        print(f"FAIL pyflakes, cell {idx} line {n}: {m.message % m.message_args}")
    failures += len(messages)
    if not messages:
        print("OK   pyflakes: no findings")

    return failures


def check_width(measure, length=120, width=22):
    """Measure a drawn bar at every angle; the barycentre is cut to whole pixels."""
    import numpy as np

    corners = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1], [-1, -1]]) * [length / 2, width / 2]
    steps = np.linspace(0, 1, 2000)[:, None]
    outline = np.concatenate([a + (b - a) * steps for a, b in zip(corners, corners[1:])])
    wrong = []
    for degrees in range(180):
        angle = np.deg2rad(degrees)
        turn = np.array([[np.cos(angle), np.sin(angle)], [-np.sin(angle), np.cos(angle)]])
        pixels = np.rint(outline @ turn + [200.5, 150.9]).astype(np.int32)
        contour = pixels[np.r_[True, np.any(np.diff(pixels, axis=0), axis=1)]].reshape(-1, 1, 2)
        measured, _ = measure((200, 150), angle, contour)
        if abs(measured - width) > 2:
            wrong.append(f"{degrees} deg: {measured:.2f}")
    if wrong:
        print(f"FAIL width of a {width} px bar is wrong at {len(wrong)} angles ({wrong[0]})")
    else:
        print(f"OK   width of a {width} px bar is right at every angle")
    return int(bool(wrong))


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
    measure, widths = None, []

    def recorded(*args):
        width, points = measure(*args)
        widths.append(float(width))
        return width, points

    for idx, src in code_cells(nb):
        stripped, changed = strip_colab(src, image_dir=IMAGE_DIR)
        for note in changed:
            print(f"{note[:4]} cell {idx}: {note[5:]}")
        print(f"RUN  cell {idx}", flush=True)
        measured = len(widths)
        exec(compile(stripped, f"<cell {idx}>", "exec"), ns)
        plt.close("all")
        if measure is None and "get_width_barycenter" in ns:
            measure, ns["get_width_barycenter"] = ns["get_width_barycenter"], recorded
        if widths[measured:]:
            print("     widths:", ", ".join(f"{width:.2f}" for width in widths[measured:]))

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
    if not widths or min(widths) < 5:
        print(f"FAIL {sum(w < 5 for w in widths)} of {len(widths)} rods have a width below 5 px")
        failures += 1
    else:
        print(f"OK   {len(widths)} rods, width at the barycentre {min(widths):.2f} px or more")
    return failures + check_width(measure)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("check", "run"):
        sys.exit("usage: notebook_ci.py check|run")
    failed = check() if mode == "check" else run()
    if failed:
        print(f"\n{failed} problem(s) found")
        sys.exit(1)
    print("\nAll good")
