# Security Policy

This project is a single Jupyter notebook that processes the grayscale images in
`ispezione-bielle-immagini/` offline, on Google Colab or in a local Jupyter
session, and runs no server. Only the latest version on `main` is supported;
earlier releases do not receive fixes.

## Reporting a vulnerability

Please do not open a public issue for security vulnerabilities.

Report suspected vulnerabilities privately using one of the following:

- GitHub's private vulnerability reporting: open the repository's **Security**
  tab and choose **Report a vulnerability**.
- Email the maintainer at **syedwaleedahmed9@gmail.com** with a description of
  the issue, steps to reproduce, and any relevant output.

You can expect an acknowledgement within a few business days.

Issues in the libraries the notebook uses but does not vendor (OpenCV, NumPy,
SciPy, Matplotlib) belong with those projects.
