#!/usr/bin/env python3
"""
Generate the web app's Boolean rules FROM model/rules.py.

The app must never contain a hand-written copy of the update rules: two
independent implementations drift, and the version a visitor sees would
eventually contradict the paper. This script emits app/rules.generated.js
mechanically from R.SYMBOLIC_RULES, which model/rules.py already proves
equivalent to the executable rules over all 8,192 states x 64 environments x
2 architectures (verify_symbolic_rules).

The generated file is then checked against the Python model, exhaustively, by
src/09_verify_js_rules.py. Do not edit app/rules.generated.js by hand.

Translation is purely syntactic:
    " and " -> " && "        " or " -> " || "        "not " -> "!"
JS and Python share the same precedence ordering (! > && > ||), so no
parentheses need to be added.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from model import rules as R          # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(HERE, "app")
os.makedirs(APP, exist_ok=True)


def to_js(expr: str) -> str:
    return (expr.replace(" and ", " && ")
                .replace(" or ", " || ")
                .replace("not ", "!"))


def main():
    L = []
    L.append("// GENERATED FILE - DO NOT EDIT BY HAND.")
    L.append("// Produced by src/08_codegen_js.py from model/rules.py")
    L.append("// (R.SYMBOLIC_RULES), and verified against the Python model over")
    L.append("// all 8192 states x 64 environments x 2 architectures by")
    L.append("// src/09_verify_js_rules.py. Edit model/rules.py instead.")
    L.append("")
    L.append("export const INPUTS = %s;" % str(R.INPUTS).replace("'", '"'))
    L.append("export const INTERNAL = %s;" % str(R.INTERNAL).replace("'", '"'))
    L.append("export const ARCHITECTURES = %s;"
             % str(R.ARCHITECTURES).replace("'", '"'))
    L.append("export const IDX = {")
    for i, n in enumerate(R.INTERNAL):
        L.append(f'  "{n}": {i},')
    L.append("};")
    L.append("export const N_STATES = %d;" % R.N_STATES)
    L.append("")
    L.append("// Node layer, for the diagram only - carries no logic.")
    L.append("export const LAYER = {")
    for n, lay in R.LAYER.items():
        L.append(f'  "{n}": "{lay}",')
    L.append("};")
    L.append("")
    L.append("/** Next value of every internal node. Pure, no side effects. */")
    L.append("export function nextBits(s, env, arch) {")
    for i, n in enumerate(R.INTERNAL):
        L.append(f"  const {n} = ((s >> {i}) & 1) === 1;")
    for n in R.INPUTS:
        L.append(f"  const {n} = !!env.{n};")
    L.append("  switch (arch) {")
    for arch in R.ARCHITECTURES:
        L.append(f'    case "{arch}": return {{')
        for node in R.INTERNAL:
            L.append(f"      {node}: ({to_js(R.SYMBOLIC_RULES[arch][node])}),")
        L.append("    };")
    L.append("    default: throw new Error('unknown architecture: ' + arch);")
    L.append("  }")
    L.append("}")
    L.append("")
    L.append("/** Packed successor of state `s`, with optional forcing. */")
    L.append("export function nextState(s, env, arch, forced) {")
    L.append("  const nb = nextBits(s, env, arch);")
    L.append("  if (forced) for (const k in forced) nb[k] = !!forced[k];")
    L.append("  let out = 0;")
    L.append("  for (let i = 0; i < INTERNAL.length; i++) {")
    L.append("    if (nb[INTERNAL[i]]) out |= (1 << i);")
    L.append("  }")
    L.append("  return out;")
    L.append("}")
    L.append("")
    L.append("/** Bit i set iff node i would change value in state `s`. */")
    L.append("export function changeMask(s, env, arch, forced) {")
    L.append("  return nextState(s, env, arch, forced) ^ s;")
    L.append("}")
    L.append("")
    L.append("export function bit(s, name) {")
    L.append("  return ((s >> IDX[name]) & 1) === 1;")
    L.append("}")
    L.append("")
    L.append("export function envCode(env) {")
    L.append("  let c = 0;")
    L.append("  INPUTS.forEach((n, i) => { if (env[n]) c |= (1 << i); });")
    L.append("  return c;")
    L.append("}")
    L.append("")
    L.append("export function envFromCode(code) {")
    L.append("  const e = {};")
    L.append("  INPUTS.forEach((n, i) => { e[n] = ((code >> i) & 1) === 1; });")
    L.append("  return e;")
    L.append("}")
    L.append("")
    L.append("/** NAD+ ladder level 0..3 from the three metabolic bits. */")
    L.append("export function nadLevel(s) {")
    L.append('  if (bit(s, "NAD_past_no_return")) return 3;')
    L.append('  if (bit(s, "NAD_depleted")) return 2;')
    L.append('  if (bit(s, "NAD_sufficient")) return 0;')
    L.append("  return 1;")
    L.append("}")
    L.append("")
    L.append("export const NAD_NAMES = [")
    L.append('  "L0 sufficient", "L1 declining", "L2 depleted",')
    L.append('  "L3 past the point of no return (latched)",')
    L.append("];")
    L.append("")
    L.append("export function classify(s) {")
    L.append('  const a = bit(s, "abort_succeeds");')
    L.append('  const r = bit(s, "phage_replicates");')
    L.append('  if (a && !r) return "abort_succeeds";')
    L.append('  if (r && !a) return "phage_replicates";')
    L.append('  if (!a && !r) return "no_infection_or_stalled";')
    L.append('  return "both_outputs_on";')
    L.append("}")
    L.append("")

    out = os.path.join(APP, "rules.generated.js")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L))
    print(f"wrote {os.path.relpath(out, HERE)}  "
          f"({len(L)} lines, {len(R.INTERNAL)} rules x {len(R.ARCHITECTURES)} architectures)")
    print("NOW RUN: python src/09_verify_js_rules.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
