#!/usr/bin/env python3
"""
Exhaustively verify the generated JavaScript model against the Python model.

This is the test that must fail the build on mismatch. It compares the full
next-state function, element by element, over

    2 architectures x 64 environments x 8,192 states = 1,048,576 successors

with no sampling. Any divergence between app/rules.generated.js and
model/rules.py is caught here, which is what makes it safe for the web app to
carry its own copy of the logic.

Exits 0 on an exact match, 1 otherwise. Requires `node` on PATH.
"""
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from model import rules as R          # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(HERE, "app")
N_ENV = 1 << len(R.INPUTS)


def main():
    node = shutil.which("node")
    if node is None:
        print("FAIL: node not found on PATH; cannot verify the generated JS.")
        return 1

    gen = os.path.join(APP, "rules.generated.js")
    if not os.path.exists(gen):
        print("FAIL: app/rules.generated.js missing. Run src/08_codegen_js.py.")
        return 1

    tmpdir = tempfile.mkdtemp(prefix="thoeris_verify_")
    binpath = os.path.join(tmpdir, "js_nextstate.bin")
    try:
        proc = subprocess.run(
            [node, os.path.join(APP, "verify_rules.mjs"), binpath],
            capture_output=True, text=True, cwd=HERE)
        if proc.returncode != 0:
            print("FAIL: node exited non-zero")
            print(proc.stdout)
            print(proc.stderr)
            return 1
        print(proc.stdout.strip())

        js = np.fromfile(binpath, dtype="<i4")
        expected = len(R.ARCHITECTURES) * N_ENV * R.N_STATES
        if js.size != expected:
            print(f"FAIL: JS produced {js.size} successors, expected {expected}")
            return 1

        mismatches = 0
        first = None
        w = 0
        for arch in R.ARCHITECTURES:
            for code in range(N_ENV):
                env = R.Env(code)
                py, _ = R.next_state_table(env, arch)
                blk = js[w:w + R.N_STATES]
                w += R.N_STATES
                bad = np.flatnonzero(blk != py.astype(np.int32))
                if bad.size:
                    mismatches += int(bad.size)
                    if first is None:
                        s = int(bad[0])
                        first = (arch, env, s, int(py[s]), int(blk[s]))

        print(f"compared {w:,} successors "
              f"({len(R.ARCHITECTURES)} architectures x {N_ENV} environments "
              f"x {R.N_STATES:,} states)")
        if mismatches:
            arch, env, s, pv, jv = first
            print(f"FAIL: {mismatches:,} mismatching successors")
            print(f"  first: {arch} {env} state {s}: python={pv} js={jv}")
            return 1

        print("PASS: generated JavaScript is identical to the Python model "
              "on every state of every environment.")
        return 0
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
