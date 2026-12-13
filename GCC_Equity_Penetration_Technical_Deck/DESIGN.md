# DESIGN — GCC Equity Penetration Technical Deck

## Style route
Universal design principles (tech project method-sharing; not academic / consulting / redgold vertical). Language of all slide content: **English**. Tone: tech-finance, evidence-driven, restrained, data-dense.

## Canvas & master (1280 × 720)
- Page padding: top/bottom 20px, left/right 72px.
- **A · Title band**: y 0–120 (title baseline ~64, 36px). Section/cover pages custom.
- **B · Content**: y 120–660 (540px usable).
- **C · Footer**: y 660–720. Left = "GCC EQUITY PENETRATION · TECHNICAL METHOD", right = `NN / 14`, both 13px.
- Footer color adapts to page background (dark pages: rgba(245,248,252,.45); light pages: rgba(11,26,46,.45)).

## Color pool (exactly 4 hex)
| Role | Hex | Use |
|---|---|---|
| Deep navy (primary) | `#0B1A2E` | Dark page bg, primary text on light, title bands |
| Cyan (secondary) | `#26C6DA` | Supporting accents, secondary data series, links |
| Gold (accent) | `#F5B942` | Control-chain highlight, hero numbers, focus only |
| Paper (light) | `#F5F8FC` | Light page bg, text on dark |

Derived tones via `rgba()` of the above only (no new hex). Border tertiary = rgba(11,26,46,.12) on light / rgba(245,248,252,.14) on dark.

### Color area allocation
- **Dark hero pages (01, 03, 05, 08, 09, 11, 14)**: navy bg ~70%, cyan ~8%, gold accent **15–20%** on focus element, paper text ~12%.
- **Light supporting pages (02, 04, 06, 07, 10, 12, 13)**: paper bg ~65%, navy ~20%, cyan ≤ 12%, gold **≤ 5%** (tiny focus only).
- At least 2 pages (06 giant number, 09 pipeline) differ from the rest by >20% in gold/accBENT area — verifiable rhythm.

### Gradient & translucency
- Hero gradient: `linear-gradient(135deg, #0B1A2E 0%, #12263f 100%)` — note #12263f is a derived stop within navy family, allowed as gradient stop only.
- Card hover/shadow: `0 8px 30px rgba(11,26,46,.18)`.
- Overlay nodes: opacity .15–.3 behind main content.

## Typography (2 families)
| Level | Size | Weight | Family | Line-height |
|---|---|---|---|---|
| Cover title | 68px | bold | Inter | 1.12 |
| Section numeral | 96px | bold | Inter | 1.0 |
| Anchor number | 92px | bold | Inter | 1.0 |
| Page title (A) | 36px | bold | Inter | 1.25 |
| Card title | 24px | 600 | Inter | 1.35 |
| Body | 20px | 400 | Inter | 1.55 |
| Formula / code / data | 20px | 500 | JetBrains Mono | 1.5 |
| Footer / caption | 13px | 400 | Inter | 1.4 |

Big data always JetBrains Mono bold, distinct from body Inter regular.

## Illustration system
- **L1 main visual**: inline `<svg>` structural diagrams (network graph, pipeline, worked example, wireframes) — allowed as structured/low-semantic elements. Must occupy ≥ 40% of content on anchor pages; sized 620×430 typical.
- **L2 supporting**: SVG bar chart (native `<Chart>` component acceptable for results page), 280×180+.
- **L3 master tag**: small mono text label, fixed footer-left position on every page.
- No photography. All visuals are consistent flat vector (nodes/edges/arrows), matching the demo's own graph language.

## Page mapping table (contract)
| # | File | Type | Role | Layout | L1 | Words | Whitespace | Color | Key constraint |
|---|---|---|---|---|---|---|---|---|---|
| 01 | 01.slide | cover | hero | full-image+riding-text | network motif SVG | 35 | 42% | navy/gold 18% | pipeline wordmark |
| 02 | 02.slide | catalog | supporting | left-title+right | — | 110 | 28% | paper/cyan | 3 entries ≥25 chars |
| 03 | 03.slide | section | transition | full-image+riding-text | evidence motif SVG | 30 | 45% | navy/gold | numeral 01 |
| 04 | 04.slide | content | supporting | asymmetric two-col 60:40 | chain diagram SVG | 180 | 26% | paper/navy | no 50:50 |
| 05 | 05.slide | section | transition | full-image+riding-text | node-edge motif SVG | 30 | 45% | navy/gold | numeral 02 |
| 06 | 06.slide | content | supporting | giant-number+insight | "54" + bar chart | 150 | 24% | paper/gold focus | number dominates |
| 07 | 07.slide | content | supporting | left-big-image+right | typed-node graph SVG | 190 | 25% | paper/cyan | graph ≥60% left |
| 08 | 08.slide | section | transition | full-image+riding-text | algorithm-flow motif SVG | 30 | 45% | navy/gold | numeral 03 |
| 09 | 09.slide | content | hero | upper-diagram+lower-cards | pipeline "1+4" SVG | 170 | 30% | navy/gold 18% | core dominates |
| 10 | 10.slide | content | supporting | left-title+right | worked example SVG | 180 | 26% | paper/navy | gloss every symbol |
| 11 | 11.slide | content | hero | chart+insight | bar chart Chart | 150 | 28% | navy/gold 16% | bars are focus |
| 12 | 12.slide | content | supporting | left-big-image+right | demo wireframe SVG | 185 | 25% | paper/cyan | wireframe left 60% |
| 13 | 13.slide | content | supporting | N-card row (3) | — | 230 | 24% | paper/navy | ≥60 words/card |
| 14 | 14.slide | ending | hero | full-image+riding-text | converged-graph SVG | 40 | 46% | navy/gold 18% | no contact slide |

## Self-check before each page
- Master A/B/C present (cover/section/ending may customize); title x consistent across content pages.
- ≤ 4 hex + rgba derivatives; ≤ 2 font families.
- ≥ 1 visual anchor (≥44px element or ≥40% B-area visual) per page.
- Adjacent pages differ in layout; no 3 symmetric in a row; gold only on focus.
- role matches STORY; hero pages carry ≥40% main visual or ≥48px anchor.
