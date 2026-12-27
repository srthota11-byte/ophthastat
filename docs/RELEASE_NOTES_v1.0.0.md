# OphthaStat 1.0.0

An independent computational biostatistics study of glaucoma-related vision tests, by Suhas Thota. **For research only: not peer reviewed, not clinically validated, and every treatment effect in it is hypothetical.**

## What it found

- **A hierarchical model forecast later visual fields better than two simple rules** in protected patients that no model had seen: by 0.161 dB (95% interval 0.073 to 0.260) against the mean of an eye's past exams and by 0.875 dB (0.694 to 1.065) against a line fitted to each eye (Holm p = 0.0027). Whether the first gain is large enough to matter is uncertain.
- **Two other planned hypotheses were not shown:** skewed slopes (Holm p = 0.6636) and baseline risk factors (Holm p = 0.0814). That is not evidence of no effect.
- **In simulated trials, fewer patients did not mean fewer exams.** Selecting likely progressors cut the number randomized but raised the number of exams once screening was counted. No analysis was safe under every pattern of dropout.
- Of 24 conclusions, 7 held in every relevant check, 10 were sensitive, 5 were reversed in at least one scenario and 2 stayed unresolved.

## What is included

- Report, two-page brief, supplement, frozen analysis plan, and a register that traces every number to a result file
- Python, R and Stan code with locked environments
- An interactive website with 577 precomputed trial designs

## Known limits

- One clinic, no external validation, diagnosis and treatment not recorded in the main dataset
- 37 of 362,781 values rebuilt on a second computer fell outside the limits fixed beforehand. Phases 3, 4A and 7 were not rebuilt there in full, and macOS is untested
- The analysis plan was frozen inside the project and not registered externally
- GitHub Actions has not started jobs since Phase 5, so the tests of this version ran locally

## Use

See the [README](https://github.com/srthota11-byte/ophthastat#run-it). Code is under the MIT License, documents and figures under CC BY 4.0. The datasets are not included and keep their own licenses.
