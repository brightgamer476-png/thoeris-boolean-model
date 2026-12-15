# The web pages

Two static, dependency-free pages, both running the Boolean model in the
browser from the same generated-and-verified rules.

```
showcase.html         the showcase: one question per section, answered live
index.html            the explorer: six toggles and a step-through tool
rules.generated.js    GENERATED - do not edit. Produced by src/08_codegen_js.py
data.json             GENERATED - do not edit. Produced by src/10_app_data.py
verify_rules.mjs      dumps the JS model's successors, for the verification test
vercel.json           static-hosting config
```

**`showcase.html` is the front door** — it makes the case for the model and
proves each claim by running it, and it is the page to put in front of someone
who does not already know the system. **`index.html` is the tool** — it hands
you the controls and assumes you know what to do with them. The showcase links
to the explorer.

Both are published as artifacts:

- Showcase: <https://claude.ai/artifact/5ZvDGKFvSBGUVnhsPDhxmJ>
- Explorer: <https://claude.ai/artifact/2vbQSfXUt4smC4FiAVuL2t>

## The organism presets, and the one that is not representable

`showcase.html` carries four real systems taken from `curation_notes.md` §4
(conflict C1) and the `organism_shown_in` column of `edges.csv`:

| System | Architecture |
|---|---|
| *B. dafuensis* FJAT-25496 | `parallel_OR` |
| *S. aureus* 08BA02176 Sau-Thoeris | `hierarchical_AND` |
| *B. cereus* MSX-D12 | sensor wiring undetermined; both reported |
| *S. equi* Seq-Thoeris | **a third architecture the model does not implement** |

The last row is deliberate and must not be "fixed". Seq-Thoeris has the first
paralog sufficient on its own, with the *second* paralog's catalytic mutant
leaving defence intact — which neither built architecture reproduces. The page
says so plainly rather than forcing the system into the nearer of the two.

## The one architectural rule

**The app does not contain a hand-written copy of the update rules.** Two
independent implementations drift, and the version a visitor sees would
eventually contradict the paper.

`rules.generated.js` is emitted mechanically from `model/rules.py`
(`SYMBOLIC_RULES`), and `src/09_verify_js_rules.py` then compares the generated
JavaScript against the Python model over

    2 architectures x 64 environments x 8,192 states = 1,048,576 successors

with no sampling. It exits non-zero on any mismatch, so it can gate a build.

If you change the model, regenerate and re-verify:

```bash
python src/08_codegen_js.py
python src/09_verify_js_rules.py    # must print PASS
python src/10_app_data.py
```

Never edit `rules.generated.js` by hand. If you find yourself typing an update
rule in JavaScript, stop.

## Running it locally

ES modules and `fetch` need a real origin, so `file://` will not work:

```bash
python -m http.server 8731 --directory app
```

then open <http://127.0.0.1:8731/>.

## Deploying

Build the bundle first, then deploy it. `app/dist/` is a build artifact and is
deliberately **not** committed, so it can never drift from the pages it is
built from:

```bash
python src/11_build_site.py      # writes app/dist/
cd app/dist
npx vercel login                 # first time only
npx vercel deploy --prod
```

The build renames the showcase to `index.html`, moves the explorer to
`explorer.html`, rewrites the showcase's explorer link to a relative one so the
site is self-contained, and slims `data.json` from 65 KB to 20 KB by dropping
the prose fields neither page renders.

A live copy is already published as a Claude artifact, which is private to its
owner until shared:
<https://claude.ai/artifact/2vbQSfXUt4smC4FiAVuL2t>

**Before making any copy public**, note that the page states it is a model,
names a source for every claim, flags that four sources are 2026 preprints,
shows the four validation mismatches rather than hiding them, explains the
sponge/glycosidase degeneracy in the interface where a user would otherwise
read it as a bug, and makes no phage-therapy claim. Keep all of that if you
edit the page.
