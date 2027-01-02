# Changelog

## v1.1 (2 January 2027)

The pipeline of 2024, preserved with its documentation, license and tests before
work on version 2 starts.

**The pipeline computes exactly what `v1.0` does.** One thing changed in its code:
the scripts read the names of their input files from the command line. In `v1.0`,
16 lines in seven scripts held fixed paths on LLNL's computers. Leftovers of the
notebooks that the scripts came from, such as cell markers, were removed from the
comments.

Added:

- The [documentation site](https://pkjha-aero.github.io/Wildfire_ML/), with a user
  guide, a JSON reference, a scientific assessment and a score card. The assessment
  marks the results that a test on public data puts in doubt.
- Tests of Steps 1 to 4 on made-up data, in `tests/`. GitHub runs them on every
  pull request.
- Checksums of the 8,591 files of 2024 results, in
  `docs/assets/results-archive.sha256`.
- `LICENSE` and `NOTICE`, for the MIT license under which `v1.0` was released, and
  `CITATION.cff`.

Moved:

- Archived and miscellaneous scripts, from the pipeline's folder to `Others/`.

## v1.0 (18 September 2024)

First release. LLNL-CODE-2001016, DOI
[10.11578/dc.20250630.1](https://doi.org/10.11578/dc.20250630.1).
