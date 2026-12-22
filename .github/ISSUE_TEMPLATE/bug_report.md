---
name: Bug report
about: Report a notebook cell that fails or a result that does not match the README
title: "[Bug] "
labels: bug
assignees: ""
---

## Description

A clear and concise description of the bug.

## Where it happens

- [ ] Setup (installing the packages or loading the images)
- [ ] Task 1: basic inspection (`TESI00`, `TESI01`, `TESI12`, `TESI21`, `TESI31`, `TESI33`)
- [ ] Task 2: distractors (`TESI44`, `TESI47`, `TESI48`, `TESI49`)
- [ ] Task 2: iron powder (`TESI90`, `TESI92`, `TESI98`)
- [ ] Documentation
- [ ] CI

## Steps to reproduce

1. Where the notebook ran (Colab, local Jupyter, or `python .github/scripts/notebook_ci.py run`)
2. ...

If you ran it in local Jupyter, check first that the Colab lines are skipped and
`folder_path` points at your local `ispezione-bielle-immagini/` folder (see
"Running" in the README).

## Expected behavior

What you expected to happen.

## Actual behavior

What actually happened. Please include:

- The cell that failed, and its error output.
- For a wrong result: the image filename, the rod, and the value you expected
  against the value reported.
- A screenshot of the annotated output image, if it helps.

## Environment

- Where it ran (Colab or local; for local, the OS):
- Python version (`python --version`):
- OpenCV version (`python -c "import cv2; print(cv2.__version__)"`):
- NumPy, SciPy and Matplotlib versions, if relevant:

## Additional context

Anything else that might help.
