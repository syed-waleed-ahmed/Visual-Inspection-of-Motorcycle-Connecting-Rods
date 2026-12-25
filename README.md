# Visual Inspection of Motorcycle Connecting Rods

[![CI](https://github.com/syed-waleed-ahmed/Visual-Inspection-of-Motorcycle-Connecting-Rods/actions/workflows/ci.yml/badge.svg)](https://github.com/syed-waleed-ahmed/Visual-Inspection-of-Motorcycle-Connecting-Rods/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/syed-waleed-ahmed/Visual-Inspection-of-Motorcycle-Connecting-Rods?sort=semver)](https://github.com/syed-waleed-ahmed/Visual-Inspection-of-Motorcycle-Connecting-Rods/releases/latest)
[![Python](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A computer-vision system for the automated visual inspection of motorcycle
connecting rods ("bielle"). Given a grayscale image of rods scattered on an
inspection plane, the system detects each rod and measures its key dimensional
features. Developed by a group of three as the final project for the **Computer Vision and
Image Processing** course (Master's in Automation Engineering); see [Authors](#authors).

## Objective

Analyse the dimensions of two different types of connecting rods:

- **Type A** – rods with **one** hole
- **Type B** – rods with **two** holes

For every rod found in an image, the system reports:

- Type (A / B) and number of holes
- Position (barycentre coordinates) and orientation of the major axis
- Length, width, and width at the barycentre
- For each hole: centre position and diameter

Positions and lengths are in pixels of the image after the correction in step 1 of the
pipeline; these pixels are square and as high as one row of the file. The images carry no
scale, so there are no values in millimetres.

## Pipeline

1. **Image loading & histogram analysis** – load the grayscale images, stretch them horizontally
   by 1.31 and inspect intensity distributions. The pixels in the files are not square; the
   factor is measured on the washers, which are round. Without it, the length of a rod would
   change by about 30% with its angle.
2. **Denoising** – reduce sensor/scan noise for cleaner segmentation.
3. **Segmentation** – threshold the rods (foreground) from the background.
4. **Connected components** – label each separate blob (rod).
5. **Feature extraction** per blob:
   - Haralick circularity measure
   - Barycentre coordinates (centre of mass of the rod's own pixels, so the holes do not count)
   - Hole detection (centre + diameter), without specks of 100 pixels or less
   - Major-axis orientation
   - Width along the minor axis
6. **Inspection report** – summarise measurements per rod.

## Tasks

- **Task 1 — Basic inspection:** Rods appear clearly separated and non-touching.
- **Task 2 — Robustness to distractors:** The system is extended to cope with a
  more realistic setup:
  - Distractor objects (e.g. screws/washers) present in the scene
  - The inspection area may be dirty due to scattered iron powder
  - Handled via **Gaussian + Bilateral filtering** and **connected-components
    analysis with threshold/area filtering**.

## Repository contents

| File | Description |
|------|-------------|
| `Final_Project_Computer_Vision.ipynb` | Main notebook with the full implementation and results |
| `ispezione-bielle-immagini/` | Input test images (`TESI*.BMP`) |
| `Visual Inspection of Motorcycle.pdf` | Project report, as submitted |
| [`CHANGELOG.md`](CHANGELOG.md) | What changed in each release |

The report keeps the numbers of the submitted version. Since version 1.0.4 the notebook
corrects the images for the shape of their pixels and computes the barycentre without the
holes, so its numbers differ.

## Tech stack

- Python 3
- [OpenCV](https://opencv.org/) (`cv2`)
- NumPy
- SciPy
- Matplotlib

## Running

The notebook was developed in **Google Colab** (it mounts Google Drive to load
the images). To run it:

- **Colab:** upload the `ispezione-bielle-immagini/` folder to your Drive and
  adjust the image-folder path, or
- **Locally (Jupyter):** replace the `google.colab.drive` mount with a local
  path to the `ispezione-bielle-immagini/` folder, then run all cells.

```bash
pip install opencv-python numpy scipy matplotlib
jupyter notebook Final_Project_Computer_Vision.ipynb
```

CI ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)) checks the notebook on every push to `main` and every pull request: valid nbformat, every image filename it uses exists with exactly that case, pyflakes, and a headless run of the image-processing cells on the images in this repo with only the Colab/Drive lines skipped. The run also checks the type and the barycentre of every rod, that rods of one type have the same length and width at every angle, and that a group of one image and an image with one rod work.

## Authors

A three-person group project, M.Sc. Automation Engineering, University of Bologna:

- Syed Waleed Ahmed
- Habiba Rehman
- Osama Khan

Course instructor: Prof. Luigi Di Stefano, academic year 2024-25.

## License

Released under the [MIT License](LICENSE). Copyright is held jointly by the three authors.
Contributions are accepted under the same licence; see [CONTRIBUTING.md](CONTRIBUTING.md).
