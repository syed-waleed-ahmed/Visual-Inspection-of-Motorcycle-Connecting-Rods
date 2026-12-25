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
        few pixels, that get_width_barycenter measures a bar of known width
        correctly at every angle, that every image has the expected rods, that a speck
        is not counted as a hole, that rods of one type have the same length and width
        at every angle, that the barycentre of a rod is the mean position of its own
        pixels, and that every step accepts a group of one image and an image with one
        rod and leaves the text above the rod readable. Matplotlib uses the Agg backend.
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

# What both inspection functions write above a rod.
ROD_TITLE = re.compile(
    r"Rod of type (?P<type>[AB])\n.*"
    r"Barycentre[^(\n]*\((?P<x>\d+), (?P<y>\d+)\)\n.*"
    r"Width: (?P<width>[\d.]+), Length: (?P<length>[\d.]+)\n",
    re.DOTALL,
)
# The type of every rod in the images, "-" for a distractor. The images of one group were
# taken from the same distance: whatever their angle, the rods of one type cover the same
# number of pixels up to 3%, so their length and width have to be the same too.
RODS = [
    {"TESI00.BMP": "AAB", "TESI01.BMP": "AAB", "TESI12.BMP": "AAB"},
    {"TESI21.BMP": "AB", "TESI31.BMP": "AB", "TESI33.BMP": "AA"},
    {"TESI44.BMP": "--A", "TESI47.BMP": "-AB", "TESI48.BMP": "-AB", "TESI49.BMP": "---B"},
    {"TESI90.BMP": "AB", "TESI92.BMP": "AAB", "TESI98.BMP": "AB"},
]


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


def inspection_titles(plt):
    """{image filename: [title of each object]} of the open inspection figures."""
    titles = {}
    for number in plt.get_fignums():
        fig = plt.figure(number)
        name = IMAGE_NAME.search(fig.get_suptitle())
        if name:
            titles[name.group()] = [ax.get_title() for ax in fig.axes]
    return titles


def covered_titles(plt):
    """The headings of the open inspection figures that lie on the text above an object."""
    covered = []
    for number in plt.get_fignums():
        fig = plt.figure(number)
        if IMAGE_NAME.search(fig.get_suptitle()):
            fig.draw_without_rendering()
            heading = fig.texts[0].get_window_extent()
            if any(heading.overlaps(ax.title.get_window_extent()) for ax in fig.axes):
                covered.append(fig.get_suptitle())
    return covered


def rod_types(titles):
    """The type of each object in one image, "-" if it is not a rod, in sorted order."""
    rods = [ROD_TITLE.match(title) for title in titles]
    return "".join(sorted(rod["type"] if rod else "-" for rod in rods))


def check_types(titles):
    failures = 0
    for name, expected in {name: types for group in RODS for name, types in group.items()}.items():
        found = rod_types(titles.get(name, []))
        if found != expected:
            print(f"FAIL {name}: found {found or 'nothing'} instead of {expected}")
            failures += 1
    if not failures:
        print("OK   type of every rod, and every distractor")
    return failures


def check_speck(get_holes_stats):
    """One pixel of another colour in a rod is not a second hole."""
    import cv2
    import numpy as np

    rod = np.ones((60, 160), dtype=np.uint8)
    cv2.circle(rod, (30, 30), 12, 0, -1)
    rod[30, 100] = 0
    contours, _ = cv2.findContours(rod, cv2.RETR_TREE, cv2.CHAIN_APPROX_NONE)
    holes = len(get_holes_stats(contours))
    print(f"{'OK  ' if holes == 1 else 'FAIL'} a plate with one hole and a speck of one pixel "
          f"has {holes} hole(s)")
    return int(holes != 1)


def check_missing_image(load_image):
    """A wrong folder or name stops the notebook at once, with the path in the message."""
    try:
        load_image(str(IMAGE_DIR), "MISSING.BMP")
    except FileNotFoundError as exc:
        named = "MISSING.BMP" in str(exc)
    else:
        named = False
    print(f"{'OK  ' if named else 'FAIL'} an image that does not exist is reported with its path")
    return int(not named)


def check_sizes(titles, tolerance=0.04):
    """Rods of one type, seen from the same distance, have one length and one width."""
    failures = 0
    for group in RODS:
        rods = [ROD_TITLE.match(title) for name in group for title in titles.get(name, [])]
        for rod_type in "AB":
            same = [rod for rod in rods if rod and rod["type"] == rod_type]
            for size in ("length", "width"):
                values = [float(rod[size]) for rod in same] or [0]
                spread = max(values) / min(values) - 1 if min(values) else 1
                failures += spread > tolerance
                print(f"{'FAIL' if spread > tolerance else 'OK  '} {size} of the {len(same)} type "
                      f"{rod_type} rods in {min(group)} to {max(group)}: "
                      f"{min(values):.2f} to {max(values):.2f}, {spread:.1%} apart")
    return failures


def check_barycentres(titles, loaded):
    """The barycentre above each rod is the mean of its pixels, cut to whole pixels."""
    import numpy as np

    wrong, count = [], 0
    for name, objects in titles.items():
        for label, title in enumerate(objects, 1):
            rod = ROD_TITLE.match(title)
            if not rod:
                continue
            count += 1
            rows, cols = np.nonzero(loaded[name]["blobs"]["label_ids"] == label)
            x, y = int(rod["x"]), int(rod["y"])
            if abs(cols.mean() - x) >= 1 or abs(rows.mean() - y) >= 1:
                wrong.append(f"{name}: ({x}, {y}) instead of ({cols.mean():.1f}, {rows.mean():.1f})")
    if wrong or not count:
        print(f"FAIL barycentre of {len(wrong)} of {count} rods is not the mean of their pixels")
        for line in wrong:
            print(f"     {line}")
        return 1
    print(f"OK   barycentre of {count} rods is the mean of their pixels")
    return 0


def check_small_groups(ns, denoisings, plt):
    """Every step runs on a group of one image and on an image with one rod."""
    import tempfile
    import traceback

    import cv2

    image = cv2.imread(str(IMAGE_DIR / "TESI00.BMP"), cv2.IMREAD_GRAYSCALE)
    groups = {
        "a group of one image": {"THREE_RODS.BMP": "AAB"},
        "an image with one rod": {"THREE_RODS.BMP": "AAB", "ONE_ROD.BMP": "A"},
    }
    failures = 0
    with tempfile.TemporaryDirectory() as folder:
        cv2.imwrite(os.path.join(folder, "THREE_RODS.BMP"), image)
        # In the file, the rod on the right starts at column 160 and the next one ends at 132.
        cv2.imwrite(os.path.join(folder, "ONE_ROD.BMP"), image[:, 140:])
        ns["folder_path"] = folder
        for label, expected in groups.items():
            for denoising in denoisings:
                for inspection in ("image_inspection", "image_inspection_with_distractors"):
                    steps = f"{label}: denoising of {denoising.__code__.co_filename}, {inspection}"
                    try:
                        task = ns["original_image_analysis"](dict.fromkeys(expected), "CI")
                        task = denoising(task, "CI")
                        task = ns["image_segmentation"](task, "CI")
                        task = ns["image_blobs_analysis"](task, "CI")
                        ns[inspection](task, "CI")
                    except Exception as exc:
                        where = traceback.extract_tb(exc.__traceback__)[-1].name
                        print(f"FAIL {steps}: {type(exc).__name__} in {where}: {exc}")
                        failures += 1
                    else:
                        found = {name: rod_types(objects)
                                 for name, objects in inspection_titles(plt).items()}
                        covered = covered_titles(plt)
                        wrong = found != expected or bool(covered)
                        failures += wrong
                        print(f"{'FAIL' if wrong else 'OK  '} {steps}: found {found}"
                              + (f", heading on the text of a rod: {covered}" if covered else ""))
                    plt.close("all")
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
    measure, widths, titles, denoisings = None, [], {}, []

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
        titles.update(inspection_titles(plt))
        plt.close("all")
        # Task 2 defines image_denoising again; both versions are checked.
        if ns.get("image_denoising") not in [None, *denoisings]:
            denoisings.append(ns["image_denoising"])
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
    failures += check_width(measure)
    failures += check_types(titles)
    failures += check_speck(ns["get_holes_stats"])
    failures += check_missing_image(ns["load_image"])
    failures += check_sizes(titles)
    failures += check_barycentres(titles, loaded)
    return failures + check_small_groups(ns, denoisings, plt)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("check", "run"):
        sys.exit("usage: notebook_ci.py check|run")
    failed = check() if mode == "check" else run()
    if failed:
        print(f"\n{failed} problem(s) found")
        sys.exit(1)
    print("\nAll good")
