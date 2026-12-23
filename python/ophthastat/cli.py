"""Command line entry point: ``ophthastat <step>``."""

import argparse
import sys

from . import pipeline
from .acquire import ChecksumError, acquire
from .config import Project
from .explore import explore
from .phase2 import ModelRunError, phase2
from .schema import SchemaError
from .split import SplitError

STEPS = {
    "acquire": (acquire, "download the pinned files and verify them"),
    "build": (pipeline.run, "validate, split and build the cohorts"),
    "explore": (explore, "write the development-only tables and figures"),
}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="ophthastat", description=__doc__)
    parser.add_argument("--root", default=".", help="project folder (default: current folder)")
    steps = parser.add_subparsers(dest="step", required=True)
    for name, (_, text) in STEPS.items():
        steps.add_parser(name, help=text)
    steps.add_parser("all", help="acquire, build and explore")
    models = steps.add_parser("phase2", help="fit, cross-validate and score M0 to M3 and M7 (needs R)")
    models.add_argument("--replicates", type=int, help="fewer simulation replicates, for a quick trial")
    args = parser.parse_args(argv)
    try:
        project = Project.load(args.root)
        if args.step == "phase2":
            phase2(project, args.replicates)
            print("phase2: done")
            return 0
        for name in STEPS if args.step == "all" else [args.step]:
            STEPS[name][0](project)
            print(f"{name}: done")
    except (
        ChecksumError,
        SchemaError,
        SplitError,
        pipeline.CountMismatchError,
        ModelRunError,
        OSError,
    ) as error:
        print(f"Stopped: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
