export type EvidenceType =
  | "protected"
  | "development"
  | "observational"
  | "sensitivity"
  | "synthetic"
  | "simulated"
  | "design";

/** `real` decides the symbol: filled for patients, hollow for invented data. */
export const EVIDENCE: Record<EvidenceType, { label: string; real: boolean | null; meaning: string }> = {
  protected: {
    label: "Real patients, protected test",
    real: true,
    meaning: "Patients set aside from the start and evaluated once, after everything was fixed.",
  },
  development: {
    label: "Real patients, development",
    real: true,
    meaning: "Patients used to build the models. Forecasts come from cross-validation inside this group.",
  },
  observational: {
    label: "Real patients, observational",
    real: true,
    meaning: "An association in recorded care. It does not show a cause.",
  },
  sensitivity: {
    label: "Real patients, sensitivity check",
    real: true,
    meaning: "The same patients analyzed again under other assumptions. Not a new confirmation.",
  },
  synthetic: {
    label: "Synthetic data",
    real: false,
    meaning: "People and measurements made by a computer. Never evidence about patients.",
  },
  simulated: {
    label: "Simulated trial, hypothetical effect",
    real: false,
    meaning: "Invented trials with an assumed treatment effect. No treatment was studied.",
  },
  design: {
    label: "Study design or audit",
    real: null,
    meaning: "A description of the data, the plan or a check of the study itself.",
  },
};
