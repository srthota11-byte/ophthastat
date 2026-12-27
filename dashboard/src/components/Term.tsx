import { useId } from "react";

const MEANING = {
  mae: ["mean absolute error", "The average distance between forecast and measured value, whatever its direction. Smaller is better."],
  rmse: ["RMSE", "Root mean squared error. Like the mean absolute error, but large misses count more."],
  crps: ["CRPS", "Continuous ranked probability score. It grades the whole range of a forecast, not only its middle. Smaller is better."],
  holm: ["Holm", "A correction for testing three hypotheses at once. It keeps the chance of any false claim at 5%."],
  coverage: ["coverage", "How often the 95% interval contains the measured value. It should be close to 95%."],
  mtd: ["MTD", "Mean total deviation: how far a visual field lies from normal for the person's age, in dB. Lower is worse."],
  rnfl: ["RNFL", "Retinal nerve fiber layer. Its thickness is measured by optical coherence tomography, in µm."],
  typei: ["Type I error", "The share of trials that declare a treatment effective although it does nothing. The target is 5%."],
  mc: ["Monte Carlo uncertainty", "The uncertainty left because a finite number of trials was simulated. It says nothing about whether the assumptions are right."],
  reliability: ["reliability", "The share of the variation between measured slopes that reflects real differences between eyes. The rest is noise."],
} as const;

/** A technical word with its meaning, on hover and focus. */
export function Term({ is, children }: { is: keyof typeof MEANING; children?: string }) {
  const id = useId();
  const [word, meaning] = MEANING[is];
  return (
    <span className="term">
      <button type="button" aria-describedby={id}>
        {children ?? word}
      </button>
      <span role="tooltip" id={id}>
        {meaning}
      </span>
    </span>
  );
}
