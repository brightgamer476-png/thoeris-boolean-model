#!/usr/bin/env python3
"""
SBML-qual export, one file per sensor architecture.

The logic is generated from model.rules.SYMBOLIC_RULES, which is exhaustively
verified against the executable rules (rules.verify_symbolic_rules), so the
exported model is provably the same model that produced the results - not a
hand-maintained second copy that can drift.

Writes: results/thoeris_type1_<architecture>.sbml
"""
import os
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from model import rules as R          # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(HERE, "results")
os.makedirs(RESULTS, exist_ok=True)

SBML_NS = "http://www.sbml.org/sbml/level3/version1/core"
QUAL_NS = "http://www.sbml.org/sbml/level3/version1/qual/version1"
MATHML_NS = "http://www.w3.org/1998/Math/MathML"


# ---------------------------------------------------------------- parser ---

class Tok:
    def __init__(self, expr):
        self.t, self.i = self._lex(expr), 0

    @staticmethod
    def _lex(e):
        out, buf = [], ""
        for ch in e.replace("(", " ( ").replace(")", " ) "):
            if ch.isspace():
                if buf:
                    out.append(buf)
                    buf = ""
            elif ch in "()":
                if buf:
                    out.append(buf)
                    buf = ""
                out.append(ch)
            else:
                buf += ch
        if buf:
            out.append(buf)
        return out

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def next(self):
        v = self.peek()
        self.i += 1
        return v


def parse(expr):
    return _or(Tok(expr))


def _or(t):
    n = [_and(t)]
    while t.peek() == "or":
        t.next()
        n.append(_and(t))
    return n[0] if len(n) == 1 else ("or", n)


def _and(t):
    n = [_not(t)]
    while t.peek() == "and":
        t.next()
        n.append(_not(t))
    return n[0] if len(n) == 1 else ("and", n)


def _not(t):
    if t.peek() == "not":
        t.next()
        return ("not", [_not(t)])
    if t.peek() == "(":
        t.next()
        v = _or(t)
        assert t.next() == ")"
        return v
    return ("var", t.next())


def collect_vars(node, acc=None, negated=False):
    """Variable -> sign ('positive'/'negative'/'dual') for listOfInputs."""
    acc = {} if acc is None else acc
    op, kids = (node if isinstance(node, tuple) else ("var", node))
    if op == "var":
        s = "negative" if negated else "positive"
        acc[kids] = "dual" if acc.get(kids, s) != s else s
    elif op == "not":
        collect_vars(kids[0], acc, not negated)
    else:
        for k in kids:
            collect_vars(k, acc, negated)
    return acc


# ---------------------------------------------------------------- mathml ---

def to_mathml(node, parent):
    op, kids = node
    if op == "var":
        ap = ET.SubElement(parent, f"{{{MATHML_NS}}}apply")
        ET.SubElement(ap, f"{{{MATHML_NS}}}eq")
        ci = ET.SubElement(ap, f"{{{MATHML_NS}}}ci")
        ci.text = f" {kids} "
        cn = ET.SubElement(ap, f"{{{MATHML_NS}}}cn")
        cn.set("type", "integer")
        cn.text = " 1 "
        return
    ap = ET.SubElement(parent, f"{{{MATHML_NS}}}apply")
    ET.SubElement(ap, f"{{{MATHML_NS}}}{op}")
    for k in kids:
        to_mathml(k if isinstance(k, tuple) else ("var", k), ap)


# ----------------------------------------------------------------- build ---

def build(arch):
    ET.register_namespace("", SBML_NS)
    ET.register_namespace("qual", QUAL_NS)
    ET.register_namespace("math", MATHML_NS)

    sbml = ET.Element(f"{{{SBML_NS}}}sbml", {
        "level": "3", "version": "1", f"{{{QUAL_NS}}}required": "true"})
    model = ET.SubElement(sbml, f"{{{SBML_NS}}}model",
                          {"id": f"Thoeris_TypeI_{arch}"})

    notes = ET.SubElement(model, f"{{{SBML_NS}}}notes")
    body = ET.SubElement(notes, "{http://www.w3.org/1999/xhtml}body")
    p = ET.SubElement(body, "{http://www.w3.org/1999/xhtml}p")
    p.text = (f"Type I Thoeris anti-phage defence, single-cell Boolean model. "
              f"Sensor architecture: {arch}. The six input species are held "
              f"constant within a run; each fixed combination is one "
              f"environment (one phage genotype against one host).")

    cl = ET.SubElement(model, f"{{{SBML_NS}}}listOfCompartments")
    ET.SubElement(cl, f"{{{SBML_NS}}}compartment",
                  {"id": "cell", "constant": "true"})

    sl = ET.SubElement(model, f"{{{QUAL_NS}}}listOfQualitativeSpecies")
    for n in R.INPUTS:
        ET.SubElement(sl, f"{{{QUAL_NS}}}qualitativeSpecies", {
            f"{{{QUAL_NS}}}id": n, f"{{{QUAL_NS}}}compartment": "cell",
            f"{{{QUAL_NS}}}constant": "true", f"{{{QUAL_NS}}}maxLevel": "1"})
    for n in R.INTERNAL:
        ET.SubElement(sl, f"{{{QUAL_NS}}}qualitativeSpecies", {
            f"{{{QUAL_NS}}}id": n, f"{{{QUAL_NS}}}compartment": "cell",
            f"{{{QUAL_NS}}}constant": "false", f"{{{QUAL_NS}}}maxLevel": "1",
            f"{{{QUAL_NS}}}initialLevel": "1" if n == "NAD_sufficient" else "0"})

    tl = ET.SubElement(model, f"{{{QUAL_NS}}}listOfTransitions")
    for node in R.INTERNAL:
        expr = R.SYMBOLIC_RULES[arch][node]
        ast = parse(expr)

        tr = ET.SubElement(tl, f"{{{QUAL_NS}}}transition",
                           {f"{{{QUAL_NS}}}id": f"tr_{node}"})
        tn = ET.SubElement(tr, f"{{{SBML_NS}}}notes")
        tb = ET.SubElement(tn, "{http://www.w3.org/1999/xhtml}body")
        tp = ET.SubElement(tb, "{http://www.w3.org/1999/xhtml}p")
        tp.text = f"{node} := {expr}"

        il = ET.SubElement(tr, f"{{{QUAL_NS}}}listOfInputs")
        for k, (v, sign) in enumerate(sorted(collect_vars(ast).items())):
            ET.SubElement(il, f"{{{QUAL_NS}}}input", {
                f"{{{QUAL_NS}}}id": f"in_{node}_{k}",
                f"{{{QUAL_NS}}}qualitativeSpecies": v,
                f"{{{QUAL_NS}}}transitionEffect": "none",
                f"{{{QUAL_NS}}}sign": sign})

        ol = ET.SubElement(tr, f"{{{QUAL_NS}}}listOfOutputs")
        ET.SubElement(ol, f"{{{QUAL_NS}}}output", {
            f"{{{QUAL_NS}}}qualitativeSpecies": node,
            f"{{{QUAL_NS}}}transitionEffect": "assignmentLevel"})

        fl = ET.SubElement(tr, f"{{{QUAL_NS}}}listOfFunctionTerms")
        ET.SubElement(fl, f"{{{QUAL_NS}}}defaultTerm",
                      {f"{{{QUAL_NS}}}resultLevel": "0"})
        ft = ET.SubElement(fl, f"{{{QUAL_NS}}}functionTerm",
                           {f"{{{QUAL_NS}}}resultLevel": "1"})
        math = ET.SubElement(ft, f"{{{MATHML_NS}}}math")
        to_mathml(ast, math)

    return ET.ElementTree(sbml)


def main():
    if not R.verify_symbolic_rules():
        print("ABORT: symbolic rules do not match executable rules")
        return 1

    for arch in R.ARCHITECTURES:
        tree = build(arch)
        ET.indent(tree, space="  ")
        path = os.path.join(RESULTS, f"thoeris_type1_{arch}.sbml")
        # Binary handle, not a path: ElementTree would otherwise open the file
        # in text mode and emit platform-native line endings, so the same model
        # exported on Windows and on Linux would differ byte-for-byte. Writing
        # bytes keeps the export reproducible across platforms.
        with open(path, "wb") as fh:
            tree.write(fh, encoding="UTF-8", xml_declaration=True)

        root = ET.parse(path).getroot()
        ns = len(list(root.iter(f"{{{QUAL_NS}}}qualitativeSpecies")))
        nt = len(list(root.iter(f"{{{QUAL_NS}}}transition")))
        print(f"wrote {os.path.relpath(path, HERE)}  "
              f"({ns} species, {nt} transitions, re-parsed OK)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
