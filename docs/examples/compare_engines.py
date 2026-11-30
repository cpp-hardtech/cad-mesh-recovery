"""Compare Verbatim and TrueForm on the same STL."""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path


def convert(cli, source, output, engine, units):
    row = {"output": str(output), "status": "failed", "exitCode": None}
    try:
        run = subprocess.run(
            [cli, str(source), "-o", str(output), "--engine", engine,
             "--units", units, "--quiet"],
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        row["exitCode"] = run.returncode
        if run.stderr:
            row["stderr"] = run.stderr.rstrip("\r\n")

        line = run.stdout.rstrip("\r\n").rsplit("\n", 1)[-1]
        prefix = "RESULT "
        if not line.startswith(prefix):
            raise ValueError("Missing RESULT line")
        result = json.loads(line[len(prefix):])
        if not isinstance(result, dict):
            raise ValueError("RESULT must be a JSON object")
        row["result"] = result

        if run.returncode not in (0, 2) or result.get("ok") is not True:
            raise ValueError(result.get("error") or f"Conversion exited with {run.returncode}")
        if not output.is_file():
            raise ValueError("No STEP file at the requested output path")
        row["status"] = "warnings" if run.returncode == 2 else "clean"
    except (OSError, ValueError) as error:
        row["error"] = str(error)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="input STL file")
    parser.add_argument("destination", type=Path, help="new directory for the two STEP files")
    parser.add_argument("--cli", default="cad_mesh_recovery", help="conversion executable")
    parser.add_argument("--units", choices=("mm", "in"), default="mm", help="STL units")
    args = parser.parse_args()

    cli = shutil.which(args.cli)
    if cli is None:
        parser.error(f"conversion executable not found: {args.cli}")
    source = args.source.absolute()
    if not source.is_file():
        parser.error(f"input STL does not exist: {args.source}")

    destination = args.destination.absolute()
    try:
        destination.mkdir()
    except OSError as error:
        parser.error(f"cannot create destination directory: {error}")

    engines = {
        mode: convert(cli, source, destination / f"{mode}.step", mode, args.units)
        for mode in ("verbatim", "trueform")
    }
    report = {"input": str(source), "units": args.units, "engines": engines}
    try:
        print(json.dumps(report, indent=2), flush=True)
    except OSError as error:
        try:
            sys.stdout.close()
        except OSError:
            pass
        print(f"Cannot write comparison report: {error}", file=sys.stderr)
        return 1
    return int(any(row["status"] == "failed" for row in engines.values()))


if __name__ == "__main__":
    raise SystemExit(main())
