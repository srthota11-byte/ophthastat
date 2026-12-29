# Risk register

Updated 27 December 2026, with Phase 9. L = likelihood and I = impact (H high, M medium, L low). Review at the start of each phase.

| ID | Risk | L | I | Response | Trigger |
|---|---|---|---|---|---|
| D1 | No open real data with repeated OCT and VF, so RQ2 stays open | Certain | H | Synthetic verification; data request; say so plainly | Someone wants to claim OCT benefit |
| D2 | UWHVF has no diagnosis; results may not reflect glaucoma | Certain | H | Restrict to abnormal fields; word claims carefully; compare direction with GRAPE | Text says "glaucoma patients" for UWHVF |
| D3 | GRAPE is too small for prediction | Certain | H | At most three parameters; intervals first; no hold-out | Unstable coefficients across folds |
| D4 | Treatment is unrecorded and confounds progression | Certain | H | No causal claims; vary rates in simulation | Observational slopes called "natural history" |
| D5 | Sicker patients are tested more often | **Happened**: waits are about 14% shorter after a 5 dB drop | M | Slopes described as possibly biased; R3 weighting in Phase 7; simulate | Slopes quoted without this caveat |
| D6 | Harvard-GDP licence breached | L | H | Excluded from MVP; never redistributed | Any of its files staged in Git |
| D7 | Hidden data errors | M | M | Contracts, plausibility rules, checksums | Count differs from the audit |
| D9 | People appear under two UWHVF record numbers | **Happened** (21 pairs) | H | Linked before splitting; one number kept; the rest may be undetected | A further identical exam, or advice from the authors |
| D10 | Test strategy is mixed and unrecorded in UWHVF | Certain | M | State it; R4 | Step changes shared by many eyes |
| D8 | A source is moved or changed | L | M | Record versions and checksums; keep a private copy | Checksum mismatch |
| S1 | Test-retest noise hides real change | H | H | Report reliability and a noise ceiling | Intervals span all plausible slopes |
| S2 | Patient or time leakage | M | H | Automated tests; a single loading path | Unexpectedly good performance |
| S3 | Test set reused after seeing results | M | H | One joint run; gate refuses a second; log | A refused attempt in the log |
| S4 | Regression to the mean mistaken for enrichment | H | H | Selection and baseline measured separately. **Measured in Phase 6B:** reuse makes controls look 21% to 143% too slow; an inactive drug "works" in 96% or more of studies without a control group | Large gain under no real prediction |
| S5 | Joint-model gain is only pooling | H | H | Pooled field-only comparator | Comparison lacks that model |
| S6 | Synthetic data favour the joint model | H | M | Add correlated noise; label | V1 quoted as patient evidence |
| S7 | Bayesian models do not converge | **Happened for M5**; M3 and M4 converge every time | M | Effects integrated out where possible; one repeat, then reported as failed | R-hat or divergences |
| S8 | Bayesian fits too slow | **Happened for M5**: over 30 minutes for one fit | M | M5 trained on 300 patients per fold, with M4 on the same patients beside it | Projected run over 12 hours |
| S9 | Simulator is wrong | L after Phase 6A | H | Closed forms, published results, `lme4` comparison and Type I error all passed; one wrong planning formula was found and fixed | Any of these checks fails after a change |
| S10 | Results depend on one noise value | H | H | Vary 0.94 to 1.97 dB; always show the range. **Confirmed** in Phase 6A: the size changes about threefold | One sample size quoted alone |
| S12 | H1 has too little power to show a 0.10 dB gain | **Confirmed**: joint power is 8% to 10% unadjusted if both true gains are 0.10 dB | H | Report joint power beside the result; any change to H1 needs a plan amendment before opening | A null result read as "no difference" |
| S14 | M3's noise assumptions fail: both eyes share visit effects, and noise varies with damage | **Happened** | H | M4 to M6 and R4; both are in the simulator, where they do not raise Type I error | Standard errors or reliability quoted without this caveat |
| S15 | Shrinkage understates the fastest decline | **Happened** in synthetic data | M | Report observed and model slopes side by side; skewed-slope model M4, which reduces the problem and does not remove it (72% coverage in the fastest 5%) | Model slopes used to count fast progressors |
| S13 | E1 depends on how baseline damage is adjusted for | **Happened in part**: both adjusted estimates agree (0.18 and 0.14), but the one without baseline adjustment includes zero | M | Three estimands reported together | One estimand quoted alone |
| S19 | β\* is unstable: 29% of its bootstrap refits are singular | **Happened**, as expected | M | Plan's label shown; later-exams estimate beside it; amendment 1 | The estimate quoted without its label |
| S20 | The GRAPE association is read as a cause, or as evidence for repeated OCT | M | H | Stated in every document; three wide intervals; no second dataset | "Predicts" or "OCT improves" in a draft |
| S21 | Phase 6A left simulator questions open | **Mostly closed** in Phase 6B: partial nulls, clustered exams, dropout by arm, uncertainty of inputs | M | A method for dropout that depends on unseen values remains for Phase 7 | A size quoted for one of these cases without its caveat |
| S16 | The mixed model is biased when fast progressors drop out | **Confirmed** in simulation (6A, 6B): 21% to 28% too small, 31% to 35% in enriched trials | H | Report two-stage slopes beside it; vary the dropout pattern; plan exams after stopping treatment | A trial size quoted from the mixed model with random dropout only |
| S17 | Simulated results are read as evidence that a treatment or endpoint works | M | H | Label on every table and figure; effects called hypothetical | A sample size or power quoted without the label |
| S18 | Assumed values (dropout strength, learning, surgery, 30% slowing) drive conclusions | H | M | Mark them as assumed; show several patterns | An assumed value cited as a finding |
| S11 | Too many analyses | M | M | Three confirmatory tests; the rest estimation | New test without amendment |
| P1 | Scope grows | H | M | MVP; authorisation at each phase | New tools without a question |
| P2 | R, Stan and Python differ between machines | L for R and Python, M for Stan | M | Lock files; tolerances; Windows first | Fits differ beyond tolerance |
| P6 | An application deadline tempts early opening of protected data | M | H | Initial report uses development results only | Request to unlock before all three are frozen |
| P3 | Work repeats published studies | H | M | State this; focus on comparison and transparency | "Novel" appears in a draft |
| P4 | Findings read as medical advice | L | H | Research-only notice; no individual predictions | A request to add patient input to the dashboard |
| P5 | Re-identification | L | H | No linkage to outside data; demographic cells under 10 suppressed; UWHVF duplicate check uses its own records only | Request to join datasets by person |
| S22 | A quick run overwrites validated results | **Fixed**: it could happen in Phases 2, 4A and 6A | H | Separate output folders; production refuses shortened runs and uncommitted code; tests compare every file | A changed file under `results/` after a test run |
| S23 | A number in the report drifts from its source | L | H | Numbers read from the claims table; `ophthastat report --check`; tests | The check reports a problem |
| S24 | Bootstrap intervals for the RNFL association are too narrow | **Happened** in synthetic data: 92% to 93% coverage | M | Stated beside the estimate; F7 in the register | The interval quoted as exact |
| S26 | Better-fitting skewed slopes are read as better forecasts | M | H | Both results stated together: `λ` is clearly above zero, and the forecast gain is 0.003 dB (−0.009 to 0.017) | "M4 is better" without saying at what |
| S27 | The mean slope is quoted without its model | M | M | M3 gives −0.140 and M4 −0.169 dB/year; show both | One value quoted alone |
| S28 | H2 is likely to end without a finding | H | M | Said before the run: power is above 99% for a 0.05 dB gain and about 5% for the gain seen | A null result read as proof that slopes are normal |
| S29 | H3 is read as a useful prediction because its interval excludes zero | M | H | R² and the 0.05 threshold stated together; no accuracy figure without the prevalence | "Predicts progression" without a size |
| S30 | The protected test of H3 misses a small real effect | **H**: power is 17% to 31% at the development gain | M | Said before the run; R² reported with its interval whatever the p-value | "Baseline data do not matter" after a null result |
| S31 | Boosting replaces H3 because it scored higher | L | H | H3 frozen as planned; the difference includes zero; a test guards the frozen files | A change in a frozen file |
| S32 | Phase 6B assumes good selection | **Handled**: weak, pessimistic and no-signal cases stand side by side | H | Always quote the no-signal case with the weak one, and examinations with patients | "Enrichment halves the trial" |
| S34 | More treated fast progressors leave, and the mixed model finds an effect that is not there | M | **H**: 11% to 14% false claims | Flagged in every table; dropout compared between arms. Two-stage slopes help here but not in S38 | Unequal dropout between arms |
| S35 | The gain from enrichment comes from assuming a proportional effect | **H** | H | Constant and unfavourable effects shown beside it; there enrichment does not reduce enrolment | A gain quoted without the form of the effect |
| S36 | A resource is counted too low, and the conclusion flips | **Happened**: one screening field was counted for a score that needs two | H | Corrected and recorded in specification 1.2; both counts shown; test added | A ratio near 1 |
| S37 | Code for Phases 4B to 7 fails on Windows or macOS | L | M | Phases 4B to 7 pass their tests on Windows 11 (27 December), except the Phase 7 test on real data, which was skipped. **Happened** on macOS in the first hosted run (29 December): one of 552 tests, a fit to made-up data that misses its convergence limit. Kept visible: [report](PHASE_10_REPORT.md#hosted-checks) | Another failure on macOS |
| P7 | GitHub checks do not start (billing or spending limit) | **Happened** through Phase 9; solved by the public release | M | Same tests run locally; rerun when the limit allows | Windows or macOS claimed as tested |
| S33 | The t-test rejects too often because gains are very skewed | L: development gains skew the safe way. With their skew reversed, the simulated family-wise error reached 7.4% | H | Owner kept the test. Descriptive [diagnostics](GAIN_DIAGNOSTICS_SPECIFICATION.md) with fixed texts stand beside the result; the sign-flip check shares the problem | Label "Like the unfavourable shape" |
| S38 | Two-stage slopes are chosen as "robust to dropout" | M | **H**: 18% false positives if more treated patients leave after an observed loss; 24% when adjusted for leaving time | State who is assumed to leave; report the assumed loss at which a conclusion changes; several estimators side by side | One estimator named as the answer to dropout |
| S39 | A robustness label is read as proof | M | H | Labels cover listed scenarios only; the register states each limit; "robust" never rests on tests that fail to reject | "Validated" or "proven" beside a label |
| S40 | One favourable sensitivity result is promoted (R² of 0.145 without the first two exams) | M | H | Marked as a lead for new data; the same patients without the 5% who gain most reach 0.02 | H3 described as supported |
| S41 | The average slope is quoted without follow-up or first-exam effects | M | M | Quote it with both: −0.09 averaged over follow-up patterns, −0.21 without first exams | −0.14 quoted alone |
| S45 | The final report is read as a published or reviewed paper | M | H | "Not peer reviewed" on its first page and in the brief; no author, journal or submission named | "Published" in an application |
| S46 | A number in a document drifts from its result file | L | H | Numbers are inserted by program; `ophthastat final --check` and a test compare 271 of them | A typed result |
| S47 | A second-machine check is quoted as a full reproduction | M | H | Five levels, fixed before the first rebuild; shortened runs count only as "partial" | "Fully reproduced" without the table |
| S48 | A cited correction changes a cited finding | L | M | Three corrections are listed and their text could not be opened; the sentences they support rest on other sources too | The text becomes available |
| S42 | The synthetic joint model is quoted as evidence for or against OCT in patients | M | H | "Synthetic, not clinical evidence" on every output; LEI-SFD's built-in link stated | Any clinical wording about Phase 4B |
| S43 | Gain from pooling patients is credited to scans | M | H | Compare C with B, never only with A | C against A quoted alone |
| S44 | Lasting shared noise is read as linked progression (false link in 52% of simulated cohorts) | M | H | Model shared noise; state that lasting noise stays undetected | A link in real data reported without repeated tests close in time |
| P8 | The model files of the protected run are lost | M: they are outside Git | L | They can be refitted with the same seeds; the gate compares checksums | `preflight` reports a missing or different model file |
| P9 | Two protected runs start at the same moment | L: found and fixed on 25 December | H | One lock from the checks to the release, shared by all working copies; folder reserved on shared storage for other machines | More than one `granted` entry |
| P10 | The temporary machine dies during the protected run | L | H | Log copied out every half second by `scripts/protected_run.sh`; no rerun without a new approval | Copied log without `released` |
| S25 | A resume or brief is read as clinical or confirmatory evidence | M | H | Evidence labels; a "not to be claimed" list; evidence table | "Validated" or "predicts" in an application |
| P11 | The website shows other numbers than the accepted results | L | H | Export by program, checksums, comparison byte for byte | `ophthastat dashboard --check` reports a problem |
| P12 | Private information becomes public with the release | L | H | [Privacy audit](FINAL_PRIVACY_AUDIT.md), owner's approval first, [rollback plan](RELEASE_AND_ROLLBACK.md) | Any finding after publication |
| P13 | A public site is read as a clinical tool | L | H | Notice on every page; no patient input; simulated effects labeled | Questions about own results from visitors |
| P14 | The website goes public before the owner decides | L | H | Automatic deployment off; Pages workflow outside `.github/workflows`; no document links by default | A deployment or a new workflow file |
| S26 | A visitor reads a simulated trial size as advice | M | H | Label on every design, notice on the page, no estimate between designs | A size quoted without "hypothetical" |

## Blockers

| Blocker | Blocks | Does not block |
|---|---|---|
| No paired longitudinal OCT and VF | RQ2 in patients | Everything else |

The Phase 1 blocker, missing R and Quarto on the Windows desktop, is resolved. The initial report is finished. The later questions are in the [future research register](IMPLEMENTATION_ROADMAP.md#future-research-register).
