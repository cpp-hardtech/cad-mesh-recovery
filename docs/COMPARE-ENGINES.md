# Compare Verbatim and TrueForm on an STL

Run [compare_engines.py](examples/compare_engines.py) with Python 3 from the
repository root. The example uses the same input file and units in both modes
and creates a new directory for `verbatim.step` and `trueform.step`.

```sh
python3 docs/examples/compare_engines.py tests/corpus/handle-lock.stl handle-lock-comparison \
  --cli ./build-dev/cad_mesh_recovery --units mm > handle-lock-comparison.json
```

Omit `--cli` when `cad_mesh_recovery` is on your `PATH`. Use `--units in` for
STL coordinates modelled in inches. The STEP files and reported volumes use
millimetres and cubic millimetres.

The JSON report has an entry under `engines` for each mode. Each entry includes
the output path, a status of `clean`, `warnings`, or `failed`, the converter
exit code, and its `RESULT` object when available. The example exits with
status 0 when both STEP files were written, including results with warnings.
It exits with status 1 when a conversion or report write fails and status 2
for invalid arguments or an unavailable destination.

Start with `solids`, `openShells`, and `warnings` to check whether each result
fits your workflow. Use `facesAfterUnify` to compare the reported face counts
after merging. Read the TrueForm fields `smoothCylinders`, `smoothFillets`, and
`smoothSkippedComponents` to see what the analytic pass recovered or skipped.
For the bundled handle-lock mesh on OCCT 7.9.3, both modes wrote one solid.
Verbatim reported 434 faces and TrueForm reported 35 faces and 17 cylinder
regions. The bundled cube produced six faces in both modes.

`stepVolumeMM3` measures the reopened STEP. `volumeDeltaPct` compares that
measurement with the B-Rep written by the same conversion. Use a separate
mesh-to-STEP comparison to assess fidelity to the source geometry.
