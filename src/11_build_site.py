#!/usr/bin/env python3
"""
Build the deployable static site into app/dist/.

The bundle is a build artifact and is NOT committed: committing it would let it
drift from the pages it is built from, which is the one failure this project
has been careful to make impossible everywhere else.

What it does, and why each step exists:

  showcase.html      -> dist/index.html     the showcase is the front door
  app/index.html     -> dist/explorer.html  the tool moves aside
  the showcase's link to the explorer is rewritten from the hosted artifact
  URL to a relative one, so the deployed site is self-contained
  data.json          -> slimmed             the two pages read only a subset of
                                            it; the prose fields nothing renders
                                            are dropped, cutting 65 KB to 20 KB

Run after src/08_codegen_js.py, src/09_verify_js_rules.py and
src/10_app_data.py, so the rules in the bundle are the verified ones.

    python src/11_build_site.py
    cd app/dist && npx vercel deploy --prod
"""
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(HERE, "app")
DIST = os.path.join(APP, "dist")

ARTIFACT_EXPLORER_URL = "https://claude.ai/artifact/2vbQSfXUt4smC4FiAVuL2t"

# Fields the two pages actually render. Everything else in data.json exists for
# other consumers and is dead weight in a browser.
KEEP_VALIDATION = ("architecture", "observation", "source", "verdict")


def main():
    for needed in ("showcase.html", "index.html", "rules.generated.js",
                   "data.json", "vercel.json"):
        if not os.path.exists(os.path.join(APP, needed)):
            print(f"FAIL: app/{needed} missing. "
                  f"Run src/08, src/09 and src/10 first.")
            return 1

    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)

    shutil.copy(os.path.join(APP, "rules.generated.js"), DIST)
    shutil.copy(os.path.join(APP, "vercel.json"), DIST)
    shutil.copy(os.path.join(APP, "index.html"),
                os.path.join(DIST, "explorer.html"))

    with open(os.path.join(APP, "showcase.html"), encoding="utf-8") as fh:
        page = fh.read()
    if ARTIFACT_EXPLORER_URL not in page:
        print("WARNING: the showcase's explorer link was not found; the "
              "deployed site may point off-site. Check showcase.html.")
    page = page.replace(ARTIFACT_EXPLORER_URL, "./explorer.html")
    with open(os.path.join(DIST, "index.html"), "w",
              encoding="utf-8", newline="\n") as fh:
        fh.write(page)

    with open(os.path.join(APP, "data.json"), encoding="utf-8") as fh:
        d = json.load(fh)
    full = os.path.getsize(os.path.join(APP, "data.json"))
    d["nodes"] = [{"id": n["id"]} for n in d["nodes"]]
    d["edges"] = [{"id": e["id"]} for e in d["edges"]]
    d["validation"] = [{k: v for k, v in r.items() if k in KEEP_VALIDATION}
                       for r in d["validation"]]
    d.pop("environments", None)
    with open(os.path.join(DIST, "data.json"), "w",
              encoding="utf-8", newline="\n") as fh:
        json.dump(d, fh, separators=(",", ":"), ensure_ascii=False)

    print(f"built {os.path.relpath(DIST, HERE)}/")
    total = 0
    for name in sorted(os.listdir(DIST)):
        size = os.path.getsize(os.path.join(DIST, name))
        total += size
        print(f"  {name:<22} {size:>7,} B")
    print(f"  {'TOTAL':<22} {total:>7,} B   "
          f"(data.json slimmed from {full:,} B)")
    print("\nDeploy with:  cd app/dist && npx vercel deploy --prod")
    return 0


if __name__ == "__main__":
    sys.exit(main())
