// GENERATED FILE - DO NOT EDIT BY HAND.
// Produced by src/08_codegen_js.py from model/rules.py
// (R.SYMBOLIC_RULES), and verified against the Python model over
// all 8192 states x 64 environments x 2 architectures by
// src/09_verify_js_rules.py. Edit model/rules.py instead.

export const INPUTS = ["phage_infection", "capsid_epitope_B1", "capsid_epitope_B2", "tad_sensor_blocker", "signal_sponge", "signal_glycosidase"];
export const INTERNAL = ["ThsB1_active", "ThsB2_active", "signal_synthesised", "signal_available", "signal_above_threshold", "ThsA_SLOG_occupied", "ThsA_filament", "ThsA_NADase_active", "NAD_sufficient", "NAD_depleted", "NAD_past_no_return", "abort_succeeds", "phage_replicates"];
export const ARCHITECTURES = ["parallel_OR", "hierarchical_AND"];
export const IDX = {
  "ThsB1_active": 0,
  "ThsB2_active": 1,
  "signal_synthesised": 2,
  "signal_available": 3,
  "signal_above_threshold": 4,
  "ThsA_SLOG_occupied": 5,
  "ThsA_filament": 6,
  "ThsA_NADase_active": 7,
  "NAD_sufficient": 8,
  "NAD_depleted": 9,
  "NAD_past_no_return": 10,
  "abort_succeeds": 11,
  "phage_replicates": 12,
};
export const N_STATES = 8192;

// Node layer, for the diagram only - carries no logic.
export const LAYER = {
  "ThsB1_active": "sensor",
  "ThsB2_active": "sensor",
  "signal_synthesised": "signal",
  "signal_available": "signal",
  "signal_above_threshold": "signal",
  "ThsA_SLOG_occupied": "effector",
  "ThsA_filament": "effector",
  "ThsA_NADase_active": "effector",
  "NAD_sufficient": "metabolic",
  "NAD_depleted": "metabolic",
  "NAD_past_no_return": "metabolic",
  "abort_succeeds": "output",
  "phage_replicates": "output",
};

/** Next value of every internal node. Pure, no side effects. */
export function nextBits(s, env, arch) {
  const ThsB1_active = ((s >> 0) & 1) === 1;
  const ThsB2_active = ((s >> 1) & 1) === 1;
  const signal_synthesised = ((s >> 2) & 1) === 1;
  const signal_available = ((s >> 3) & 1) === 1;
  const signal_above_threshold = ((s >> 4) & 1) === 1;
  const ThsA_SLOG_occupied = ((s >> 5) & 1) === 1;
  const ThsA_filament = ((s >> 6) & 1) === 1;
  const ThsA_NADase_active = ((s >> 7) & 1) === 1;
  const NAD_sufficient = ((s >> 8) & 1) === 1;
  const NAD_depleted = ((s >> 9) & 1) === 1;
  const NAD_past_no_return = ((s >> 10) & 1) === 1;
  const abort_succeeds = ((s >> 11) & 1) === 1;
  const phage_replicates = ((s >> 12) & 1) === 1;
  const phage_infection = !!env.phage_infection;
  const capsid_epitope_B1 = !!env.capsid_epitope_B1;
  const capsid_epitope_B2 = !!env.capsid_epitope_B2;
  const tad_sensor_blocker = !!env.tad_sensor_blocker;
  const signal_sponge = !!env.signal_sponge;
  const signal_glycosidase = !!env.signal_glycosidase;
  switch (arch) {
    case "parallel_OR": return {
      ThsB1_active: (phage_infection && capsid_epitope_B1),
      ThsB2_active: (phage_infection && capsid_epitope_B2),
      signal_synthesised: ((ThsB1_active || ThsB2_active) && !tad_sensor_blocker),
      signal_available: (signal_synthesised && !signal_sponge && !signal_glycosidase),
      signal_above_threshold: (signal_available),
      ThsA_SLOG_occupied: (signal_above_threshold),
      ThsA_filament: (ThsA_SLOG_occupied),
      ThsA_NADase_active: (ThsA_filament),
      NAD_sufficient: (!NAD_past_no_return && !NAD_depleted && !ThsA_NADase_active),
      NAD_depleted: (NAD_past_no_return || (ThsA_NADase_active && (NAD_depleted || !NAD_sufficient))),
      NAD_past_no_return: (NAD_past_no_return || (NAD_depleted && ThsA_NADase_active)),
      abort_succeeds: (NAD_past_no_return),
      phage_replicates: (phage_infection && !abort_succeeds),
    };
    case "hierarchical_AND": return {
      ThsB1_active: (phage_infection && capsid_epitope_B1),
      ThsB2_active: (ThsB1_active),
      signal_synthesised: ((ThsB1_active && ThsB2_active) && !tad_sensor_blocker),
      signal_available: (signal_synthesised && !signal_sponge && !signal_glycosidase),
      signal_above_threshold: (signal_available),
      ThsA_SLOG_occupied: (signal_above_threshold),
      ThsA_filament: (ThsA_SLOG_occupied),
      ThsA_NADase_active: (ThsA_filament),
      NAD_sufficient: (!NAD_past_no_return && !NAD_depleted && !ThsA_NADase_active),
      NAD_depleted: (NAD_past_no_return || (ThsA_NADase_active && (NAD_depleted || !NAD_sufficient))),
      NAD_past_no_return: (NAD_past_no_return || (NAD_depleted && ThsA_NADase_active)),
      abort_succeeds: (NAD_past_no_return),
      phage_replicates: (phage_infection && !abort_succeeds),
    };
    default: throw new Error('unknown architecture: ' + arch);
  }
}

/** Packed successor of state `s`, with optional forcing. */
export function nextState(s, env, arch, forced) {
  const nb = nextBits(s, env, arch);
  if (forced) for (const k in forced) nb[k] = !!forced[k];
  let out = 0;
  for (let i = 0; i < INTERNAL.length; i++) {
    if (nb[INTERNAL[i]]) out |= (1 << i);
  }
  return out;
}

/** Bit i set iff node i would change value in state `s`. */
export function changeMask(s, env, arch, forced) {
  return nextState(s, env, arch, forced) ^ s;
}

export function bit(s, name) {
  return ((s >> IDX[name]) & 1) === 1;
}

export function envCode(env) {
  let c = 0;
  INPUTS.forEach((n, i) => { if (env[n]) c |= (1 << i); });
  return c;
}

export function envFromCode(code) {
  const e = {};
  INPUTS.forEach((n, i) => { e[n] = ((code >> i) & 1) === 1; });
  return e;
}

/** NAD+ ladder level 0..3 from the three metabolic bits. */
export function nadLevel(s) {
  if (bit(s, "NAD_past_no_return")) return 3;
  if (bit(s, "NAD_depleted")) return 2;
  if (bit(s, "NAD_sufficient")) return 0;
  return 1;
}

export const NAD_NAMES = [
  "L0 sufficient", "L1 declining", "L2 depleted",
  "L3 past the point of no return (latched)",
];

export function classify(s) {
  const a = bit(s, "abort_succeeds");
  const r = bit(s, "phage_replicates");
  if (a && !r) return "abort_succeeds";
  if (r && !a) return "phage_replicates";
  if (!a && !r) return "no_infection_or_stalled";
  return "both_outputs_on";
}
