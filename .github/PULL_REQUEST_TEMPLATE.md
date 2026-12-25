## What and why

<!-- What does this change, and what problem does it solve? Link the issue, for example "Fixes #123". -->

## How it was tested

<!-- The commands you ran, which annotated images you looked at, and what changed in them. -->

## Checklist

- [ ] `python .github/scripts/notebook_ci.py check` passes (valid nbformat, image filenames match the files in `ispezione-bielle-immagini/` exactly, cells parse and are pyflakes-clean)
- [ ] `python .github/scripts/notebook_ci.py run` passes (every code cell runs and every referenced image loads)
- [ ] The annotated output images for each affected task were checked by eye (say which images, and what changed)
- [ ] The notebook still runs on Colab: the `google.colab` import, `drive.mount(...)` and the Drive `folder_path` line are kept
- [ ] README updated if behaviour or results changed
