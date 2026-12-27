"""Command line entry point: ``ophthastat <step>``."""

import argparse
import sys

from . import confirm_cli, confirmatory, dashboard_export, final_report, pipeline
from .acquire import ChecksumError, acquire
from .biomarker_inputs import CohortError
from .config import OUTPUTS, Project
from .evidence import check as check_report
from .evidence import report
from .explore import explore
from .phase2 import ModelRunError, phase2
from .phase3 import STAGES as BAYES_STAGES
from .phase3 import phase3
from .phase4a import STAGES as BIOMARKER_STAGES
from .phase4a import phase4a
from .phase4b import STAGES as JOINT_STAGES
from .phase4b import phase4b
from .phase5 import STAGES as RISK_STAGES
from .phase5 import phase5
from .phase6a import STAGES, phase6a
from .phase6b import STAGES as ENRICHMENT_STAGES
from .phase6b import phase6b
from .phase7 import STAGES as SENSITIVITY_STAGES
from .phase7 import phase7
from .risk_inputs import RiskInputError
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
    trials = steps.add_parser(
        "phase6a", help="simulate trials with hypothetical effects (needs R for one check)"
    )
    trials.add_argument("--workers", type=int, help="processes; does not change any result")
    trials.add_argument("--scale", type=float, default=1.0, help="share of the replicates, for a quick trial")
    trials.add_argument("--stages", nargs="+", choices=STAGES, default=STAGES)
    enrich = steps.add_parser(
        "phase6b", help="enrichment and advanced trial simulation, hypothetical effects"
    )
    enrich.add_argument("--workers", type=int, help="processes; does not change any result")
    enrich.add_argument("--scale", type=float, default=1.0, help="share of the replicates, for a quick trial")
    enrich.add_argument("--stages", nargs="+", choices=ENRICHMENT_STAGES, default=ENRICHMENT_STAGES)
    robust = steps.add_parser("phase7", help="robustness and sensitivity analysis, no protected data")
    robust.add_argument("--workers", type=int, help="processes; does not change any result")
    robust.add_argument(
        "--scale", type=float, default=1.0, help="share of the replicates; outcomes are then invented"
    )
    robust.add_argument("--stages", nargs="+", choices=SENSITIVITY_STAGES, default=SENSITIVITY_STAGES)
    joint = steps.add_parser("phase4b", help="joint model of fields and RNFL, synthetic data only (needs R)")
    joint.add_argument("--workers", type=int, help="processes; does not change any result")
    joint.add_argument("--scale", type=float, default=1.0, help="share of the replicates, for a quick trial")
    joint.add_argument("--stages", nargs="+", choices=JOINT_STAGES, default=JOINT_STAGES)
    baseline = steps.add_parser("phase4a", help="baseline RNFL and later change in GRAPE (needs R)")
    baseline.add_argument(
        "--scale", type=float, default=1.0, help="share of the replicates, for a quick trial"
    )
    baseline.add_argument("--stages", nargs="+", choices=BIOMARKER_STAGES, default=BIOMARKER_STAGES)
    bayes = steps.add_parser("phase3", help="Bayesian longitudinal models (needs R, cmdstanr and CmdStan)")
    bayes.add_argument("--scale", type=float, default=1.0, help="share of the replicates, for a quick trial")
    bayes.add_argument("--stages", nargs="+", choices=BAYES_STAGES, default=BAYES_STAGES)
    risk = steps.add_parser("phase5", help="predict later slopes from baseline measurements, H3 (needs R)")
    risk.add_argument("--scale", type=float, default=1.0, help="share of the replicates, for a quick trial")
    risk.add_argument("--stages", nargs="+", choices=RISK_STAGES, default=RISK_STAGES)
    write = steps.add_parser(
        "report", help="collect the numbers and draw the figures of the integrated report"
    )
    write.add_argument(
        "--check", action="store_true", help="only compare the finished report with its sources"
    )
    final = steps.add_parser("final", help="numbers, figures, README and claim register of the final report")
    final.add_argument("--finish", action="store_true", help="write the README and the claim register")
    final.add_argument(
        "--check", action="store_true", help="only compare the finished documents with their sources"
    )
    site = steps.add_parser("dashboard", help="write the static data of the dashboard from accepted results")
    site.add_argument("--check", action="store_true", help="only compare the data with the results")
    for phase in (models, trials, enrich, robust, joint, baseline, bayes, write, risk, final):
        phase.add_argument(
            "--output",
            choices=OUTPUTS,
            help="where to write. Default: results/ for a full run, scratch/smoke/ for a quick trial",
        )
    confirm = steps.add_parser("confirm", help="the protected evaluation of H1 to H3 and its preparation")
    confirm.add_argument(
        "action", choices=confirm_cli.ACTIONS, help="see docs/PROTECTED_EVALUATION_SPECIFICATION.md"
    )
    confirm.add_argument("--synthetic", action="store_true", help="the rehearsal namespace (made-up data)")
    confirm.add_argument("--output", choices=OUTPUTS, help="for rehearse and multiplicity")
    args = parser.parse_args(argv)
    try:
        project = Project.load(args.root)
        if args.step == "confirm":
            return confirm_cli.main(project, args.action, args.synthetic, args.output)
        if args.step == "report":
            if not args.check:
                report(project, args.output)
                print("report: numbers and figures written. Next: quarto render, then report --check")
                return 0
            for problem in (problems := check_report(project)):
                print(problem, file=sys.stderr)
            print(f"report: {len(problems)} problems")
            return 1 if problems else 0
        if args.step == "dashboard":
            if not args.check:
                print(f"dashboard: data written to {dashboard_export.build(project.root)}")
                return 0
            for problem in (problems := dashboard_export.check(project.root)):
                print(problem, file=sys.stderr)
            print(f"dashboard: {len(problems)} problems")
            return 1 if problems else 0
        if args.step == "final":
            if args.check:
                for problem in (problems := final_report.check(project)):
                    print(problem, file=sys.stderr)
                print(f"final: {len(problems)} problems")
                return 1 if problems else 0
            if args.finish:
                final_report.finish(project)
                print("final: README and claim register written")
                return 0
            final_report.build(project, args.output)
            print("final: numbers and figures written. Next: quarto render, final --finish, final --check")
            return 0
        if args.step == "phase2":
            phase2(project, args.replicates, args.output)
            print("phase2: done")
            return 0
        if args.step == "phase3":
            phase3(project, args.scale, args.stages, args.output)
            print("phase3: done")
            return 0
        if args.step == "phase4a":
            phase4a(project, args.scale, args.stages, args.output)
            print("phase4a: done")
            return 0
        if args.step == "phase5":
            phase5(project, args.scale, args.stages, args.output)
            print("phase5: done")
            return 0
        if args.step == "phase6a":
            phase6a(project, args.workers, args.scale, args.stages, args.output)
            print("phase6a: done")
            return 0
        if args.step == "phase6b":
            phase6b(project, args.workers, args.scale, args.stages, args.output)
            print("phase6b: done")
            return 0
        if args.step == "phase7":
            phase7(project, args.workers, args.scale, args.stages, args.output)
            print("phase7: done")
            return 0
        if args.step == "phase4b":
            phase4b(project, args.workers, args.scale, args.stages, args.output)
            print("phase4b: done")
            return 0
        for name in STEPS if args.step == "all" else [args.step]:
            STEPS[name][0](project)
            print(f"{name}: done")
    except (
        ChecksumError,
        SchemaError,
        SplitError,
        pipeline.CountMismatchError,
        CohortError,
        ModelRunError,
        RiskInputError,
        confirmatory.EvaluationError,
        OSError,
    ) as error:
        print(f"Stopped: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
