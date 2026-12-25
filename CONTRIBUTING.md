# Contributing

This repository is a record of a finished group project for the Computer Vision
and Image Processing course (M.Sc. Automation Engineering, University of Bologna,
academic year 2024-25). It is maintained on a best-effort basis, so the most
useful contributions help others reproduce the work or keep the notebook running
as the README describes.

By participating, you agree to abide by our [Code of Conduct](CODE_OF_CONDUCT.md).

## What is welcome

- Reports of problems reproducing the work: a cell that fails, an image that does
  not load, or measurements that differ from the outputs saved in the notebook.
- Fixes to the documentation (README).
- Small fixes to the notebook's code cells that keep the pipeline and the two
  tasks described in the README.

## Development setup

Python 3 with OpenCV, NumPy, SciPy and Matplotlib; CI uses Python 3.11. The
notebook was developed in Google Colab, where it mounts Google Drive to find the
images; the README's [Running](README.md#running) section covers both Colab and a
local run. Locally, with Jupyter installed:

```bash
pip install opencv-python numpy scipy matplotlib
jupyter notebook Final_Project_Computer_Vision.ipynb
```

To run it in local Jupyter, skip `from google.colab import drive` (first code
cell) and `drive.mount(...)`, and set `folder_path` to your local
`ispezione-bielle-immagini/` folder. Restore those lines before committing (see
[Conventions](#conventions)).

To run every code cell on the images in this repository without editing the
notebook, use the CI script's `run` mode (below). It shows no figures, so open the
notebook in Colab or Jupyter to look at the results.

## Checks

CI runs on every push to `main` and every pull request. Before opening a pull
request, run the same checks from the repository root:

```bash
pip install nbformat pyflakes opencv-python-headless numpy scipy matplotlib
python .github/scripts/notebook_ci.py check
python .github/scripts/notebook_ci.py run
```

`check` validates the notebook's nbformat, checks that every image filename the
code cells use exists in `ispezione-bielle-immagini/` with exactly that case, and
checks that every code cell parses and that the cells together are pyflakes-clean.
`run` executes the code cells in order with Matplotlib's Agg backend, the Colab and
Drive lines skipped and the image folder pointed at `ispezione-bielle-immagini/`,
then checks:

- every referenced image was loaded;
- `get_width_at_barycentre` measures a drawn bar of known width correctly at every angle,
  and no rod gets a width below 5 pixels;
- every image has the expected rods and distractors, and a speck is not counted as a hole;
- rods of one type, in images taken from the same distance, have the same length and
  width at every angle (within 4%);
- the barycentre of a rod is the mean position of its own pixels;
- every step runs on a group of one image and on an image with one rod, and the heading of
  the figure does not cover the text above the rod.

Both modes are in
[`.github/scripts/notebook_ci.py`](.github/scripts/notebook_ci.py), called from
[`.github/workflows/ci.yml`](.github/workflows/ci.yml).

CI does not check the orientation, or the position and the diameter of the holes. A
change to a code cell should also be checked by eye: run the notebook and look at the
annotated images for the task it affects. Say in the pull request which images you looked
at and what changed.

## Conventions

- Image filenames in the code match the files in `ispezione-bielle-immagini/`
  exactly, including case (`TESI00.BMP`, not `tesi00.bmp`). CI runs on Linux, where
  case matters, and fails on a mismatch.
- The committed notebook stays runnable on Colab as the README describes: keep
  `from google.colab import drive`, `drive.mount(...)` and the
  `folder_path = "/content/drive/..."` assignment. The CI script skips the first
  two, points the third at `ispezione-bielle-immagini/`, and changes nothing else.
- Each group of images is a dictionary keyed by filename (`first_task`,
  `second_task_1`, `second_task_3`), and each step stores its result in the image's
  entry (`original`, `denoised`, `binary`, `blobs`). CI's `run` check finds the
  loaded images through these entries, so keep that structure.
- The notebook pins no versions: there is no requirements file, so a local install
  and CI both get the current OpenCV, NumPy, SciPy and Matplotlib. Dependabot
  updates only the GitHub Actions that CI uses (see
  [`.github/dependabot.yml`](.github/dependabot.yml)).
- Contributions are accepted under the MIT License, like the rest of the project
  (see [`LICENSE`](LICENSE)).

## Pull requests

1. Create a branch from `main`.
2. Keep the change focused, and update the README if behaviour or results change.
3. Run the checks above, and look at the output images for the task your change
   affects.
4. Open a pull request describing the motivation and the change.

## Reporting issues

Use the issue templates. For a bug, include where you ran the notebook (Colab or
local Jupyter), the cell that failed and its error output, the image filenames
involved, and your Python and OpenCV versions.

Do not report security vulnerabilities as public issues. Follow the
[security policy](SECURITY.md) instead.
