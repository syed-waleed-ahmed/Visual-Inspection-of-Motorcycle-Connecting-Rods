# Summary

<!-- What does this change do, and why? -->

## Related issues

<!-- e.g. Closes #123 -->

## Type of change

- [ ] Bug fix
- [ ] Improvement to the notebook's image-processing pipeline
- [ ] Documentation
- [ ] CI

## Checklist

- [ ] `python .github/scripts/notebook_ci.py check` passes (valid nbformat, image filenames match the files in `ispezione-bielle-immagini/` exactly, cells parse and are pyflakes-clean)
- [ ] `python .github/scripts/notebook_ci.py run` passes (every code cell runs and every referenced image loads)
- [ ] The annotated output images for each affected task were checked by eye (say which images, and what changed)
- [ ] The notebook still runs on Colab: the `google.colab` import, `drive.mount(...)` and the Drive `folder_path` line are kept
- [ ] README updated if behaviour or results changed
