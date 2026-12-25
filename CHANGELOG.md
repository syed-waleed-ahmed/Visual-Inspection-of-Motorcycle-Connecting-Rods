# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- The title page of the project report lists the authors by name only. The other pages are unchanged.

## [1.0.5] - 2026-12-25

All figures and measurements are the same as in 1.0.4.

### Fixed

- An image that does not exist stops the notebook at once, and the message says which file is missing. Before, `load_image` only printed a line, and the notebook then failed with a `TypeError` of Matplotlib.

### Changed

- The code cells are reorganised. Both inspection functions now share the code that measures a rod.
- Every function has one name and one definition: `image_denoising_bilateral` and `connected_components_analysis_filtered` belong to the second task, and `get_width_barycenter` is now `get_width_at_barycentre`.
- The notebook has headings, so Jupyter, Colab and GitHub show an outline.

## [1.0.4] - 2026-12-25

The measurements no longer depend on how a rod lies on the plane, and the barycentre is that of the metal. All lengths, widths, positions, orientations and hole diameters change; rod types, numbers of holes and distractors are the same as in 1.0.3 for all 13 images.

### Fixed

- The images are squeezed horizontally, so the length and the width of a rod changed by about 30% with its angle. `load_image` stretches each image by 1.31, a factor measured on the washers. Lengths are now in square pixels, as high as one row of the file (#15, #18).
- The barycentre counted the holes as metal. For type A rods it was 5 to 8 pixels too close to the large end. It now comes from the rod's own pixels, and the width at the barycentre is measured there (#16, #18).
- A group of one image and an image with one rod stopped the notebook. Both work now, and the heading of the figure does not cover the text above a single rod (#17, #18).
- An inner contour of 100 pixels or less is not counted as a hole (#18).

| Rods | Length in 1.0.3 | Length in 1.0.4 | Width in 1.0.3 | Width in 1.0.4 |
| --- | --- | --- | --- | --- |
| type A, TESI00, 01, 12 | 136.68 to 177.31 | 177.00 to 177.76 | 37.25 to 49.74 | 49.30 to 50.00 |
| type B, TESI00, 01, 12 | 100.14 to 131.73 | 131.10 to 132.20 | 26.89 to 35.08 | 35.08 to 35.80 |
| type A, TESI21, 31, 33 | 187.09 to 208.42 | 224.38 to 225.84 | 51.30 to 58.19 | 63.20 to 63.51 |
| type B, TESI21, 31 | 126.15 to 156.71 | 166.09 to 166.91 | 37.40 to 45.05 | 45.06 to 46.25 |
| type A, TESI44, 47, 48 | 182.09 to 192.34 | 218.60 to 219.13 | 53.20 to 56.35 | 61.09 to 61.27 |
| type B, TESI47, 48, 49 | 128.38 to 129.37 | 161.87 to 162.17 | 42.40 to 42.68 | 44.57 to 44.60 |
| type A, TESI90, 92, 98 | 147.00 to 181.23 | 193.02 to 194.10 | 44.06 to 54.00 | 53.99 to 54.63 |
| type B, TESI90, 92, 98 | 109.79 to 128.02 | 142.70 to 143.18 | 33.56 to 38.30 | 38.34 to 39.37 |

The submitted report, `Visual Inspection of Motorcycle.pdf`, is unchanged and keeps the old numbers.

### Changed

- CI checks the type of every rod, that rods of one type have the same length and width at every angle, the barycentre against the rod's pixels, and every step on one image and on one rod (#18).
- The social preview image shows the figure of the current notebook (#19).

## [1.0.3] - 2026-12-24

The width at the barycentre is now measured across the rod. Three saved results change; everything else is the same.

### Fixed

- `get_width_barycenter` took the two contour points closest to the minor axis, even when both lay on the same side of the rod. The width was then the distance between two neighbouring pixels. It now takes the closest point on each side (#13).
- The inspection with distractors keeps every contour point (`CHAIN_APPROX_NONE`), like the first task. Before, there was often no point near the axis (#13).

| Image | 1.0.2 | 1.0.3 |
| --- | --- | --- |
| TESI44 | 1.41 | 22.20 |
| TESI47 | 1.00 | 21.26 |
| TESI48 | 1.00 | 21.26 |

Rod types, holes, barycentres, orientations, lengths and all other widths are unchanged.

### Changed

- CI measures a drawn bar of known width at 180 angles and fails if a rod gets a width below 5 pixels (#13). `CONTRIBUTING.md` describes this (#14).
- CI pins its actions to commit SHAs and does not keep the checkout token (#11).
- The repository has a code of conduct, contributing guide, security policy and issue templates (#10), and `CONTRIBUTING.md` says that the notebook pins no dependency versions (#12).

## [1.0.2] - 2026-12-17

The notebook is now pyflakes-clean. Its results are unchanged: run headless before and after, all 13 images give the same blob counts.

- The third task's area-filtered connected-components function is now `connected_componentets_analysis_filtered()` instead of a redefinition of `connected_componentets_analysis()`. `image_blobs_analysis()` takes the function to apply through a new `cc_analysis` argument, which defaults to the unfiltered one, and the third task passes the filtered one. Two unused `stats` assignments are removed (#3).
- CI now fails on any pyflakes finding in the notebook; the allowlist of known findings is gone (#3).
- MIT License, with all three authors as copyright holders (#4, #9). The README credits the three-person group that built the project (#8) and has CI, release, Python and license badges (#5).
- Dependabot keeps GitHub Actions current (#6, #7).

## [1.0.1] - 2026-12-10

The notebook now finds every image on a case-sensitive file system, such as Linux or a Colab session.

- `ispezione-bielle-immagini/Tesi33.bmp` is renamed to `TESI33.BMP`, the name the notebook loads. The old name worked only where the file system ignores case, such as Windows (#2).
- CI checks that the notebook is valid nbformat, that every image it uses exists with exactly that case, and that its code cells parse and pass pyflakes. It then runs the image-processing cells headless on the images in this repository (#2).

## [1.0.0] - 2026-11-26

First release: the Computer Vision and Image Processing final project (M.Sc. Automation Engineering, University of Bologna).

A classical computer-vision pipeline for grayscale images of connecting rods: denoising, Otsu thresholding, connected components, contours and image moments. For each rod it reports the type (one or two holes), position, orientation, length, width and width at the barycentre, and each hole's centre and diameter, and it stays robust to distractor objects and scattered iron powder.

Stack: Python, OpenCV, NumPy, SciPy, Jupyter.

[Unreleased]: https://github.com/syed-waleed-ahmed/Visual-Inspection-of-Motorcycle-Connecting-Rods/compare/v1.0.5...HEAD
[1.0.5]: https://github.com/syed-waleed-ahmed/Visual-Inspection-of-Motorcycle-Connecting-Rods/compare/v1.0.4...v1.0.5
[1.0.4]: https://github.com/syed-waleed-ahmed/Visual-Inspection-of-Motorcycle-Connecting-Rods/compare/v1.0.3...v1.0.4
[1.0.3]: https://github.com/syed-waleed-ahmed/Visual-Inspection-of-Motorcycle-Connecting-Rods/compare/v1.0.2...v1.0.3
[1.0.2]: https://github.com/syed-waleed-ahmed/Visual-Inspection-of-Motorcycle-Connecting-Rods/compare/v1.0.1...v1.0.2
[1.0.1]: https://github.com/syed-waleed-ahmed/Visual-Inspection-of-Motorcycle-Connecting-Rods/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/syed-waleed-ahmed/Visual-Inspection-of-Motorcycle-Connecting-Rods/releases/tag/v1.0.0
