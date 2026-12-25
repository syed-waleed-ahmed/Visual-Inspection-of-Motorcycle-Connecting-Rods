"""CI checks for Final_Project_Computer_Vision.ipynb.

    python .github/scripts/notebook_ci.py check    checks the file without running it
    python .github/scripts/notebook_ci.py run      runs the code cells and checks the results

The notebook was written for Google Colab: it imports google.colab and mounts Google Drive to
find the images. Those lines cannot run in CI, so this script skips them and nothing else.
CONTRIBUTING.md lists what both modes check.
"""

import ast
import os
import re
import sys
import tempfile
import traceback
import warnings
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import nbformat
import numpy as np
from pyflakes import checker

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
    r"Width: (?P<width>[\d.]+), Length: (?P<length>[\d.]+)\n"
    r"Width at [Bb]arycent(?:er|re): (?P<width_at_barycentre>[\d.]+)",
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


def report(ok, message):
    """Print the result of one check. Returns the number of failures, 0 or 1."""
    print(f"{'OK  ' if ok else 'FAIL'} {message}")
    return int(not ok)


# The notebook


def code_cells(nb):
    """(cell index, source) for every code cell, in notebook order."""
    return [(i, cell.source) for i, cell in enumerate(nb.cells) if cell.cell_type == "code"]


def strip_colab(source, image_dir=None):
    """Skip the Colab-only lines; with image_dir, also repoint the Drive folder.

    Returns the new source and a note for each line that changed.
    """
    lines, notes = [], []
    for line in source.splitlines():
        indent = line[: len(line) - len(line.lstrip())]
        if any(pattern.match(line) for pattern in COLAB_ONLY):
            lines.append(indent + "pass")
            notes.append(f"skipped: {line.strip()}")
        elif image_dir is not None and DRIVE_FOLDER.match(line):
            lines.append(f"{indent}folder_path = {str(image_dir)!r}")
            notes.append(f"changed to {image_dir.name}/: {line.strip()}")
        else:
            lines.append(line)
    return "\n".join(lines) + "\n", notes


def referenced_images(nb):
    """The image filenames in the code cells, each once, in order."""
    return list(dict.fromkeys(
        name for _, source in code_cells(nb) for name in IMAGE_NAME.findall(source)
    ))


# Checks of the file


def check_format(nb):
    try:
        nbformat.validate(nb)
    except nbformat.ValidationError as exc:
        return report(False, f"{NOTEBOOK.name} is not valid nbformat: {exc.message}")
    return report(True, f"{NOTEBOOK.name} is valid nbformat {nb.nbformat}.{nb.nbformat_minor}")


def check_image_names(nb):
    """Every image exists with exactly that case; Windows would accept another."""
    on_disk = set(os.listdir(IMAGE_DIR))
    names = referenced_images(nb)
    failures = report(bool(names), f"the code cells name {len(names)} images")
    for name in names:
        message = f"{IMAGE_DIR.name}/{name}"
        if name not in on_disk:
            similar = [other for other in on_disk if other.lower() == name.lower()]
            message += f" does not exist, but {similar[0]} does" if similar else " does not exist"
        failures += report(name in on_disk, message)
    return failures


def check_code(nb):
    """Every code cell parses, and pyflakes finds nothing in the cells as one module."""
    failures = 0
    lines, origins = [], []
    for index, source in code_cells(nb):
        stripped, notes = strip_colab(source)
        for note in notes:
            print(f"     cell {index}, {note}")
        try:
            ast.parse(stripped)
        except SyntaxError as exc:
            failures += report(False, f"cell {index} does not parse: line {exc.lineno}: {exc.msg}")
            continue
        for number, line in enumerate(stripped.splitlines(), 1):
            lines.append(line)
            origins.append((index, number))

    tree = ast.parse("\n".join(lines) + "\n", filename=NOTEBOOK.name)
    findings = checker.Checker(tree, filename=NOTEBOOK.name).messages
    for finding in sorted(findings, key=lambda finding: finding.lineno):
        index, number = origins[finding.lineno - 1]
        print(f"     cell {index} line {number}: {finding.message % finding.message_args}")
    return failures + report(not findings, f"pyflakes has {len(findings)} findings")


# What the notebook shows


def inspection_titles():
    """{image filename: [title of each object]} of the open inspection figures."""
    titles = {}
    for number in plt.get_fignums():
        fig = plt.figure(number)
        name = IMAGE_NAME.search(fig.get_suptitle())
        if name:
            titles[name.group()] = [ax.get_title() for ax in fig.axes]
    return titles


def covered_titles():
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


def found_rods(titles):
    """(image filename, label, match of ROD_TITLE) of every rod in all images."""
    matches = [
        (name, label, ROD_TITLE.match(title))
        for name, objects in titles.items() for label, title in enumerate(objects, 1)
    ]
    return [(name, label, rod) for name, label, rod in matches if rod]


def execute(nb):
    """Run the code cells in order. Returns their names and the titles of all objects."""
    names, titles = {"__name__": "__main__"}, {}
    for index, source in code_cells(nb):
        stripped, notes = strip_colab(source, image_dir=IMAGE_DIR)
        for note in notes:
            print(f"     cell {index}, {note}")
        print(f"RUN  cell {index}", flush=True)
        exec(compile(stripped, f"<cell {index}>", "exec"), names)
        titles.update(inspection_titles())
        plt.close("all")
    return names, titles


# Checks of the results


def check_loaded(names, loaded):
    failures = 0
    for name in names:
        ok = name in loaded
        shape = "{1}x{0}".format(*loaded[name]["original"].shape) if ok else "was not loaded"
        failures += report(ok, f"{name}: {shape}")
    return failures


def check_types(titles):
    failures = 0
    for group in RODS:
        for name, expected in group.items():
            found = rod_types(titles.get(name, []))
            failures += report(found == expected, f"{name}: rods {found or 'none'}, expected {expected}")
    return failures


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
                failures += report(
                    spread <= tolerance,
                    f"{size} of the {len(same)} type {rod_type} rods in {min(group)} to {max(group)}: "
                    f"{min(values):.2f} to {max(values):.2f}, {spread:.1%} apart",
                )
    return failures


def check_barycentres(titles, loaded):
    """The barycentre above each rod is the mean of its pixels, cut to whole pixels."""
    rods, wrong = found_rods(titles), []
    for name, label, rod in rods:
        rows, cols = np.nonzero(loaded[name]["blobs"]["label_ids"] == label)
        x, y = int(rod["x"]), int(rod["y"])
        if abs(cols.mean() - x) >= 1 or abs(rows.mean() - y) >= 1:
            wrong.append(f"{name}: ({x}, {y}) instead of ({cols.mean():.1f}, {rows.mean():.1f})")
    return report(
        rods and not wrong,
        f"barycentres of {len(rods)} rods, {len(wrong)} not at the mean of the pixels"
        + "".join(f"\n     {line}" for line in wrong),
    )


def check_proportions(titles):
    """A rod is longer than wide, and not wider at its barycentre than as a whole.

    A width below 5 pixels is the distance of two neighbouring points of the outline.
    """
    rods, wrong = found_rods(titles), []
    for name, label, rod in rods:
        length, width, shaft = (float(rod[size]) for size in ("length", "width", "width_at_barycentre"))
        if not 5 <= shaft <= width < length:
            wrong.append(f"{name}, object {label}: {length} x {width}, {shaft} at the barycentre")
    return report(
        rods and not wrong,
        f"proportions of {len(rods)} rods, {len(wrong)} impossible"
        + "".join(f"\n     {line}" for line in wrong),
    )


# Checks of single functions


def check_width_at_barycentre(measure, length=120, width=22):
    """Measure a drawn bar at every angle; the barycentre is cut to whole pixels."""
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
            wrong.append(f"{measured:.2f} at {degrees} degrees")
    return report(not wrong, f"width of a drawn bar of {width} px, wrong at {len(wrong)} of 180 angles"
                  + (f": {wrong[0]}" if wrong else ""))


def check_speck(get_holes_stats):
    """One pixel of another colour in a rod is not a second hole."""
    rod = np.ones((60, 160), dtype=np.uint8)
    cv2.circle(rod, (30, 30), 12, 0, -1)
    rod[30, 100] = 0
    contours, _ = cv2.findContours(rod, cv2.RETR_TREE, cv2.CHAIN_APPROX_NONE)
    holes = len(get_holes_stats(contours))
    return report(holes == 1, f"a plate with one hole and a speck of one pixel has {holes} hole(s)")


def check_missing_image(load_image):
    """A wrong folder or name stops the notebook at once, with the path in the message."""
    try:
        load_image(str(IMAGE_DIR), "MISSING.BMP")
    except FileNotFoundError as exc:
        named = "MISSING.BMP" in str(exc)
    else:
        named = False
    return report(named, "an image that does not exist is reported with its path")


def check_small_groups(names):
    """Every step runs on a group of one image and on an image with one rod."""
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
        names["folder_path"] = folder
        for label, expected in groups.items():
            for denoising in ("image_denoising", "image_denoising_bilateral"):
                for inspection in ("image_inspection", "image_inspection_with_distractors"):
                    steps = f"{label}, {denoising}, {inspection}"
                    try:
                        task = names["original_image_analysis"](dict.fromkeys(expected), "CI")
                        task = names[denoising](task, "CI")
                        task = names["image_segmentation"](task, "CI")
                        task = names["image_blobs_analysis"](task, "CI")
                        names[inspection](task, "CI")
                    except Exception as exc:
                        where = traceback.extract_tb(exc.__traceback__)[-1].name
                        failures += report(False, f"{steps}: {type(exc).__name__} in {where}: {exc}")
                    else:
                        found = {name: rod_types(objects) for name, objects in inspection_titles().items()}
                        covered = covered_titles()
                        failures += report(
                            found == expected and not covered,
                            f"{steps}: {found}"
                            + (f", heading on the text of a rod: {covered}" if covered else ""),
                        )
                    plt.close("all")
    return failures


def check(nb):
    return check_format(nb) + check_image_names(nb) + check_code(nb)


def run(nb):
    plt.switch_backend("Agg")
    # plt.show() is a no-op with Agg; that is expected here.
    warnings.filterwarnings("ignore", message=".*non-interactive, and thus cannot be shown")

    names, titles = execute(nb)
    # Every step of the notebook stores its result under the name of the image.
    loaded = {
        image: results
        for group in names.values() if isinstance(group, dict)
        for image, results in group.items() if isinstance(results, dict) and "original" in results
    }
    return (
        check_loaded(referenced_images(nb), loaded)
        + check_types(titles)
        + check_sizes(titles)
        + check_barycentres(titles, loaded)
        + check_proportions(titles)
        + check_width_at_barycentre(names["get_width_at_barycentre"])
        + check_speck(names["get_holes_stats"])
        + check_missing_image(names["load_image"])
        + check_small_groups(names)
    )


if __name__ == "__main__":
    modes = {"check": check, "run": run}
    if len(sys.argv) != 2 or sys.argv[1] not in modes:
        sys.exit("usage: notebook_ci.py check|run")
    failed = modes[sys.argv[1]](nbformat.read(NOTEBOOK, as_version=4))
    if failed:
        sys.exit(f"\n{failed} problem(s) found")
    print("\nAll good")
