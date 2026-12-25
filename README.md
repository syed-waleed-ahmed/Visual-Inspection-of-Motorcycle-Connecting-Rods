# Visual Inspection of Motorcycle Connecting Rods

A computer vision notebook that finds motorcycle connecting rods in grayscale images, tells their
two types apart and measures them. It uses classical image processing with OpenCV and no machine
learning. It is the final project of a group of three for the course Computer Vision and Image
Processing (Master's in Automation Engineering, University of Bologna).

[![CI](https://github.com/syed-waleed-ahmed/Visual-Inspection-of-Motorcycle-Connecting-Rods/actions/workflows/ci.yml/badge.svg)](https://github.com/syed-waleed-ahmed/Visual-Inspection-of-Motorcycle-Connecting-Rods/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/syed-waleed-ahmed/Visual-Inspection-of-Motorcycle-Connecting-Rods?sort=semver)](https://github.com/syed-waleed-ahmed/Visual-Inspection-of-Motorcycle-Connecting-Rods/releases/latest)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

[Notebook](Final_Project_Computer_Vision.ipynb) · [Report](Visual%20Inspection%20of%20Motorcycle.pdf) ·
[Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md)

![The result for the image TESI47: a washer marked as a distractor, a rod of type A and a rod of
type B, each rod with its holes, barycentre, orientation, length and width](docs/inspection-example.png)

*The result for one image: the washer is left out, and both rods are measured.*

## Contents

- [What it measures](#what-it-measures)
- [How it works](#how-it-works)
- [The two tasks](#the-two-tasks)
- [Running the notebook](#running-the-notebook)
- [Checks](#checks)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [Security](#security)
- [Authors](#authors)
- [License](#license)

## What it measures

A rod of **type A** has one hole, a rod of **type B** has two. For every rod in an image, the
notebook reports:

- Its type and its holes, each with centre and diameter
- The position of its barycentre and the orientation of its major axis
- Its length, its width, and its width at the barycentre

Positions and lengths are in pixels of the image after the correction in step 1 below; these
pixels are square and as high as one row of the file. The images carry no scale, so there are no
values in millimetres.

## How it works

1. **Loading:** the images are stretched horizontally by 1.31, because the pixels in the files are
   not square. The factor is measured on the washers, which are round. Without it, the length of
   a rod would change by about 30% with its angle.
2. **Denoising:** a Gaussian filter. For the images with iron powder, a bilateral filter follows.
3. **Segmentation:** Otsu's threshold separates the dark objects from the bright background.
4. **Connected components:** every separate blob gets a label.
5. **Measurement** of each blob:
   - The holes are inner contours that are round (Haralick's circularity) and larger than 100
     pixels.
   - The barycentre is the centre of mass of the rod's own pixels, so the holes do not count.
   - The orientation comes from the central moments.
   - Length and width are the sides of the smallest enclosing rectangle.
   - The width at the barycentre is measured along the minor axis.

## The two tasks

- **First task:** the rods do not touch each other, and there is nothing else in the images.
- **Second task:** the system also handles two harder cases.
  - Other objects, such as screws and washers, are told from the rods by their holes and the
    circularity of their outline.
  - Scattered iron powder is removed by the bilateral filter and by dropping blobs of 100 pixels
    or less.

Rods that touch each other are not handled: they would count as one object. The image folder has
two such images, `TESI50.BMP` and `TESI51.BMP`, which the notebook does not use.

## Running the notebook

The notebook was developed in Google Colab and reads the images from Google Drive. With a small
change it also runs in a local Jupyter. The images are in
[`ispezione-bielle-immagini/`](ispezione-bielle-immagini/) ("inspection of connecting rods,
images").

**In Colab:** upload the folder to your Drive, set `folder_path` in the second code cell to its
place there, and run all cells.

**Locally with Jupyter:** install the packages and open the notebook.

```bash
pip install notebook opencv-python numpy scipy matplotlib
jupyter notebook Final_Project_Computer_Vision.ipynb
```

Then remove `from google.colab import drive` in the first code cell and `drive.mount(...)` in the
second, set `folder_path = "ispezione-bielle-immagini"`, and run all cells.

## Checks

CI runs the whole notebook on the images of this repository. It checks the type and the barycentre
of every rod, and that rods of one type have the same length and width at every angle.
[CONTRIBUTING.md](CONTRIBUTING.md#checks) lists all checks and says how to run them.

## Documentation

| Document | Contents |
|---|---|
| [`Final_Project_Computer_Vision.ipynb`](Final_Project_Computer_Vision.ipynb) | The code, step by step, with all results |
| [`Visual Inspection of Motorcycle.pdf`](Visual%20Inspection%20of%20Motorcycle.pdf) | The project report as submitted |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | How to set up, run and check a change, and what fits this project |
| [`CHANGELOG.md`](CHANGELOG.md) | What changed in each release |
| [`CITATION.cff`](CITATION.cff) | How to cite this work |

The report keeps the numbers of the submitted version. Since version 1.0.4 the notebook corrects
the images for the shape of their pixels and computes the barycentre without the holes, so its
numbers differ.

## Contributing

Reports of problems with reproducing the work are the most useful help.
[CONTRIBUTING.md](CONTRIBUTING.md) says what is welcome, and the
[Code of Conduct](CODE_OF_CONDUCT.md) applies.

## Security

Please report a vulnerability privately, as [SECURITY.md](SECURITY.md) describes.

## Authors

- Syed Waleed Ahmed
- Habiba Rehman
- Osama Khan

Course instructor: Prof. Luigi Di Stefano, academic year 2024-25.

## License

Released under the [MIT License](LICENSE). Copyright is held jointly by the three authors.
Contributions are accepted under the same licence.
