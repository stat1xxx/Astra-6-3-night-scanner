# The Night Scanner

*One walking street, 9 shots, 35 seconds, up to 5 people tracked at once — and one question nobody has asked a computer before: who is going to 7-Eleven?*

| Film | What it does |
|---|---|
| [![preview](media/preview.webp)](media/astra-night-scanner.mp4) | ASTRA 6.3 watches a night street in Thailand, gives every passer-by a tracking ID, runs motion radar and edge scan, and colours each track **gold** or **cyan**. Gold means one thing. The legend arrives at the end. |

**Contents** · [Abstract](#abstract) · [Findings](#findings) · [1. Background](#1-background) · [2. Methods](#2-methods) · [3. Results](#3-results) · [4. Checks](#4-checks) · [5. Community review](#5-community-review) · [6. Limitations](#6-limitations) · [Reproduce it](#reproduce-it) · [FAQ](#faq) · [Statements](#statements) · [References](#references)

---

## Abstract

Thailand has 16,491 7-Eleven stores (September 2026) [1]. On a busy night street there is usually one within sight, and another one across the road from it. Every tourist who has been there knows the walk: no plan, no list, and somehow you end up holding a toastie and a Thai iced tea.

ASTRA 6.3 tried to see it coming. Each person in frame is detected, boxed, numbered and followed across the shot. A motion radar plots them relative to the camera; an edge scan reads the scene. Each track is then classified into two states: **cyan** (not yet) and **gold** (going to 7-Eleven within the next ten minutes). Over 140 samples, **32.4 %** of all track-moments were gold, and at least one gold track was on screen **67.9 %** of the time.

## Findings

| # | Question | Answer | Evidence |
|---|---|---|---|
| F1 | How many shots? | **9** | film, HUD "SHOT n / 09" |
| F2 | Most people tracked at once | **5** | `data/tracks.csv`, Fig. 2 |
| F3 | Share of track-moments marked gold | **32.4 %** | `data/verify.py` |
| F4 | Share of time with at least one gold on screen | **67.9 %** | `data/verify.py` |
| F5 | Stated confidence | **99.4 %** | legend card, 00:32.2 |
| F6 | Confirmed 7-Eleven visits | **not measured** | §6 |

---

## 1. Background

*Table 1. Setting.*

| Item | Value |
|---|---|
| Place | night walking street, Thailand |
| Footage | handheld phone, 3840 × 2160, 30 fps |
| Length | 35.0 s, 9 shots |
| 7-Eleven stores in Thailand | 16,491, end of Sep 2026 [1] |
| Typical distance to the nearest one | shorter than this README |

## 2. Methods

```mermaid
flowchart LR
    A[4K street footage] --> B[person boxes<br/>+ tracking IDs]
    B --> C[motion radar<br/>bearing + range]
    B --> D[edge scan]
    C --> E[track state]
    D --> E
    E -->|gold| F[going to 7-Eleven]
    E -->|cyan| G[not yet]
    F --> H[HUD: boxes, chips,<br/>active-tracks panel]
    G --> H
    H --> I[palette pass<br/>red→cyan, green→gold]
    I --> J[legend card]
```

- **Tracks.** Each person gets a box, an ID chip (`#01`…) and a dot on the radar. IDs restart each shot.
- **Active tracks panel.** Bottom right; one chip per live track, coloured by state.
- **Palette pass** (`code/recolor.py`). The HUD was built in red and green and recoloured into the ASTRA palette after the fact:
  - Outside the footage window: every red hue → cyan, every green hue → gold. Brightness and saturation are kept.
  - Inside the footage window: only the overlay. Box lines are found as long, thin, straight runs of the overlay colour; ID chips as solid rectangles; the crosshair as the one row that is red almost edge to edge. Everything connected to those, within reach, is recoloured. Neon signs are left alone.
- **Legend.** A card at 00:32.2 states what gold means.
- **Measurement.** `data/tracks.csv` reads the active-tracks panel four times a second and counts gold and cyan chips.

## 3. Results

![Fig. 1](figures/01-palette.jpg)
*Fig. 1. Left: the HUD as built. Right: after the palette pass. The street is unchanged; only the interface changed sides.*

![Fig. 2](figures/02-tracks-over-time.png)
*Fig. 2. Gold and cyan tracks over the film. Between 19 and 27 s nobody is going to 7-Eleven, which is the least believable part of the film.*

*Table 2. Summary of `data/tracks.csv`.*

| Measure | Value |
|---|---|
| Samples | 140 (4 per second) |
| Mean active tracks | 3.7 |
| Mean gold tracks | 1.2 |
| Gold share of track-moments | 32.4 % |
| Samples with ≥ 1 gold | 67.9 % |
| Peak active tracks | 5 |

## 4. Checks

| Check | Result |
|---|---|
| `active = gold + cyan` for every sample | passes (`python data/verify.py`) |
| Palette pass leaves neon signs alone | mostly; a few short neon strokes next to box lines turn cyan |
| Same person, same colour through a shot | yes, states do not flip mid-shot |
| Follow-up at the store | not done |

## 5. Community review

| Reviewer | Comment | Response |
|---|---|---|
| Tourist | "It's 100 %, not 32 %." | The other 68 % have already been. |
| 7-Eleven cashier | "Toastie?" | Yes. |
| Statistician | "Where is the ground truth?" | Inside the 7-Eleven. |
| Person #03, shot 2 | — | Went to 7-Eleven. |

## 6. Limitations

- **No ground truth.** Nobody was followed to the store. The 99.4 % confidence on the legend card is the film's, not a measurement.
- **The classifier is staged.** Track colours are part of the film's design; they are not the output of a trained model.
- **The palette pass is a post-process.** It recolours the overlay by colour and shape; a few neon pixels next to box lines get recoloured too.
- **Short sample.** 35 seconds, one street, one night.

## Reproduce it

```bash
pip install -r requirements.txt
python data/verify.py                          # headline numbers
python figures/make_figures.py                 # Fig. 2
python figures/make_figures.py frame.png       # Fig. 1, from a source frame
python code/recolor.py run 0 1050 out.mp4 source.mp4   # palette pass on the source film
```

| Folder | Contents |
|---|---|
| [`code/`](code) | the palette pass and legend card |
| [`data/`](data) | track counts as CSV, with a verify script |
| [`figures/`](figures) | the two figures and their script |
| [`media/`](media) | the film, a preview and stills |

## FAQ

**Can it really tell who is going to 7-Eleven?** No. Then again, neither can anyone else, and it is still right most of the time.

**Why gold?** 7-Eleven's own colours were taken.

**Is this real footage?** Yes, filmed by the author, with the people in it agreeing to appear.

**Will it work in Japan?** Different chain, same walk.

## Statements

**Consent.** The footage was filmed by stat1xxx; people in frame agreed to appear.
**Ethics.** No toasties were harmed. Several were eaten.
**Author contributions.** GPT-6.3 Astra: tracking HUD, classification, legend. stat1xxx: filming, concept, release.
**Funding.** None. Snacks self-funded.
**Data availability.** Everything is in this repository.

## References

1. The Nation Thailand (25 Nov 2026). *CP All to end 7-Eleven operations in Cambodia on Dec 25 as two Makro stores stay open* — Thailand store count at end of September 2026.

---

<sub>Staged concept. "GPT-6.3 Astra" is a fictional character used for this film. The footage is real; the classification into gold and cyan is part of the film's design and predicts nothing. No one was tracked outside the film.</sub>
