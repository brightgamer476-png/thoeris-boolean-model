# The talk

**Deck:** <https://claude.ai/artifact/Qmp4twCgDYKV1EKe4PD515>
(16 slides, 16:9, downloads as PowerPoint or PDF from the share menu)

Speaker notes are attached to each slide as presenter notes — they are not
printed on the slides themselves. Open the deck in Present mode to see them.

Audience: a Systems Biology course that knows general systems biology but has
not met Thoeris. 12–15 minutes plus questions.

## Timing plan

| # | Slide | Minutes | What has to land |
|---|---|---|---|
| 1 | cover | 0:15 | — |
| 2 | immunity | 0:45 | Three defence strategies; the third is ours |
| 3 | abi | 1:00 | The cell dies either way; only the phage's escape differs |
| 4 | cascade | 1:30 | Sensor and killer are separate, joined by a diffusing messenger |
| 5 | counter | 1:00 | Three counter-measures, **two** points of attack |
| 6 | question | 0:15 | The question is about logic, not rates |
| 7 | boolean | 1:15 | What a Boolean model is; why it suits this question |
| 8 | model | 1:00 | Scale, exhaustiveness, and the dropped counter-arm |
| 9 | defence | 0:50 | One counter-measure is enough |
| 10 | headline | 1:30 | **Where** you act decides what you rescue |
| 11 | doubles | 0:50 | Combining buys nothing — a clean negative |
| 12 | architecture | 1:00 | Backup exists under one wiring only |
| 13 | validation | 1:00 | Each wiring fails the other's dataset; we did not fix it |
| 14 | limits | 1:10 | The asymmetry is really two-way |
| 15 | app | 0:50 | Live demo |
| 16 | close | 0:30 | Three lines, then stop |

**Total ≈ 13:40**, leaving buffer inside a 15-minute slot. If you are running
long, cut slide 11 (doubles) — it is the most compressible, and slide 16
mentions nothing that depends on it.

## Live demo script (slide 15, ~40 seconds)

1. Infection + epitope B1, no counter-measures. Press **Step** repeatedly —
   the cascade lights up node by node and the NAD⁺ ladder walks to L3.
2. Turn on **Signal sponge**, press **Run to the end**. The chain stops at the
   signal; the outcome flips to *phage replicates*.
3. Perturbation panel → `signal_available` → **force ON**. Defence returns.
   That is the headline result in three clicks.
4. If there is time: switch sponge off, glycosidase on. Nothing changes, and
   the page raises a banner explaining why. The degeneracy, visible.

**Fallback if the network is down:** the three cards on slide 15 plus this
script describe it adequately. Do not apologise for it.

## Two things not to say

- Never "our model reveals that sensor architectures differ." The 2025 Nature
  Microbiology paper reports that. The model supplies the functional
  consequence. Someone in the room may know the source.
- Never imply this predicts phage-therapy outcomes. It is a single-cell logic
  model. The interventions it points at are laboratory tools for broadening
  phage host range.
