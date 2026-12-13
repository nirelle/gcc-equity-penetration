# STORY — GCC Equity Penetration: Technical Methodology Deck

## ① User intent alignment

- **Audience**: Internal technical review / method-sharing session — engineers, data analysts and business stakeholders who need to understand *how* the ownership-penetration demo was built, not just what it shows.
- **Core goal**: After viewing, the audience should believe the solution is methodologically rigorous and reproducible, remember the pipeline "ownership evidence → graph edges → graph algorithms → solved controller → interactive demo", and feel confident extending it to real data sources.
- **Length**: 14 slides. Hero quota = 4 (28.6%): cover (01), algorithm stack (09), solved results (11), ending (14).
- **Visual tone**: Tech-finance, evidence-driven, restrained, data-dense, deep-navy + cyan + gold.
- **Content boundary**: MUST cover — problem definition, data sources & coverage, graph data model, each graph algorithm, look-through math, representative solved results, demo features, validation. MUST NOT — investment advice, fabricated numbers, unverifiable percentages. Language: **all slides in English**.

## ② Layout skeleton

- **Total pages & chapters**: 14 pages, 3 chapters.
  - Chapter 01 "Why & What" → section cover on page 03, range 03–04.
  - Chapter 02 "Data & Model" → section cover on page 05, range 05–07.
  - Chapter 03 "Algorithms & Demo" → section cover on page 08, range 08–13.
  - Catalog (02) declares exactly these 3 chapters; there are exactly 3 `type: section` covers (03, 05, 08), numbered 01/02/03 continuously, titles and page ranges matching the catalog verbatim.
- **Hero pages**: 01 (cover), 09 (algorithm stack), 11 (solved results), 14 (ending). Any two heroes separated by ≥ 1 supporting page. Ratio 4/14 = 28.6%.
- **Rhythm**: 01 peak → 02 valley → 03 transition → 04 valley → 05 transition → 06 valley → 07 valley → 08 transition → 09 peak → 10 valley → 11 peak → 12 valley → 13 valley → 14 peak. No 3 consecutive valleys. Chapter entries use transition.
- **Asymmetric budget**: 12 of 14 pages asymmetric (86%), well above 40%.
- **Symmetric budget**: only 2 pages symmetric — 11 (chart+insight) and 13 (N-card row). All other pages use asymmetric layouts.
- **Left-big-image + asymmetric-two-col combined**: pages 04, 07, 12 = 3 pages (≤ 40% of 14).

## ③ Page outline

### 01 — Cover
- title: "From Ownership Evidence to Ultimate Control"
- type: cover | role: hero | rhythm: peak
- layout: full-image + riding text
- visual: L1 abstract network/graph motif (SVG, deep navy), gold control-chain highlight; L3 project tag
- visual_role: anchor
- density: ~35 words / 1 L1 / whitespace ~42%
- anti_pattern: no centered plain title on flat background; no decorative 200×70 thumbnail
- description: Title + subtitle "A graph-algorithmic approach to equity penetration across 54 GCC-listed companies". Big visual anchor with the pipeline wordmark EVIDENCE → EDGES → ALGORITHMS → CONTROLLER.

### 02 — Agenda
- title: "Roadmap"
- type: catalog | role: supporting | rhythm: valley
- layout: left title band + right content
- visual: L3 chapter numerals 01/02/03
- visual_role: evidence
- density: ~110 words / 0 images / whitespace ~28%
- anti_pattern: no three equal cards; each chapter entry must carry a one-line purpose statement (≥ 25 chars)
- description: Three chapters — 01 Why & What (03–04), 02 Data & Model (05–07), 03 Algorithms & Demo (08–13). Framing sentence: we turn disclosure evidence into a computable control graph.

### 03 — Section 01
- title: "Why & What"
- type: section | role: transition | rhythm: transition
- layout: full-image + riding text
- visual: L1 abstract evidence-to-graph motif (SVG)
- visual_role: atmosphere
- density: ~30 words / 1 L1 / whitespace ~45%
- anti_pattern: no four-card preview; no body paragraphs
- description: Chapter numeral 01, "Why & What", one line: defining the ownership-penetration problem and the questions a control graph must answer.

### 04 — The problem
- title: "What equity penetration must answer"
- type: content | role: supporting | rhythm: valley
- layout: asymmetric two-column (60:40)
- visual: L1 SVG chain diagram (government → fund → holding → listed co, with % on edges); L2 question list
- visual_role: evidence
- density: ~180 words / 1 L1 / whitespace ~26%
- anti_pattern: no 50:50 even split; no equal-width card row
- description: Framing — a listed company's direct shareholders are only the surface; the real controller sits several layers up, diluted through funds and holding vehicles. Three questions the graph must solve: Who ultimately controls? How much is really owned after dilution? Where are cross-holdings and concert parties?

### 05 — Section 02
- title: "Data & Model"
- type: section | role: transition | rhythm: transition
- layout: full-image + riding text
- visual: L1 abstract node-edge motif (SVG)
- visual_role: atmosphere
- density: ~30 words / 1 L1 / whitespace ~45%
- anti_pattern: no four-card preview; no body paragraphs
- description: Chapter numeral 02, "Data & Model", one line: sourcing listed-company ownership and encoding it as a weighted directed graph.

### 06 — Data sources & coverage
- title: "Six markets, one evidence base"
- type: content | role: supporting | rhythm: valley
- layout: giant number + insight
- visual: L1 giant "54" anchor; L2 bar chart of listed companies by country; L2 source stack
- visual_role: anchor
- density: ~150 words / 1 chart + 1 big number / whitespace ~24%
- anti_pattern: no equal-width KPI cards; the big number must dominate, not be tucked into a card corner
- description: 54 listed companies across 6 GCC markets — 19 Saudi, 17 UAE, 6 Qatar, 5 Kuwait, 3 Bahrain, 4 Oman. Judgment: cross-market breadth is what makes cross-border penetration non-trivial. Sources — annual reports, exchange disclosures (Tadawul/ADX/DFM/QSE/Boursa Kuwait/Bahrain Bourse/MSX), MarketScreener/Investing.com public data; each shareholding becomes a weighted edge.

### 07 — Graph data model
- title: "Ownership evidence becomes a weighted digraph"
- type: content | role: supporting | rhythm: valley
- layout: left big diagram + right text
- visual: L1 SVG typed-node graph (government / sovereign fund / holding / listed / person) with a labeled weighted edge; L2 legend
- visual_role: evidence
- density: ~190 words / 1 L1 / whitespace ~25%
- anti_pattern: no flattening into a table; no shrinking the graph to a 200×70 thumbnail
- description: Nodes = entities typed as government, sovereign fund, holding company, listed company or person/family. Directed edge A→B with weight = A's stake in B, carrying note / concert / approx provenance. 123 nodes and 190 edges total. Judgment: typing nodes is what lets control rules distinguish a sovereign backer from a minority investor.

### 08 — Section 03
- title: "Algorithms & Demo"
- type: section | role: transition | rhythm: transition
- layout: full-image + riding text
- visual: L1 abstract algorithm-flow motif (SVG)
- visual_role: atmosphere
- density: ~30 words / 1 L1 / whitespace ~45%
- anti_pattern: no four-card preview; no body paragraphs
- description: Chapter numeral 03, "Algorithms & Demo", one line: solving the ultimate controller with graph algorithms and exposing it through an interactive demo.

### 09 — The algorithm stack
- title: "One core, four supporting algorithms"
- type: content | role: hero | rhythm: peak
- layout: upper big diagram + lower cards
- visual: L1 SVG pipeline showing core (reverse traversal + weight propagation + control rule) feeding 4 supporting algorithms; L2 big "1+4" anchor
- visual_role: anchor
- density: ~170 words / 1 L1 + 4 mini-cards / whitespace ~30%
- anti_pattern: no five equal-width cards in a row; the core algorithm must dominate the four supporting ones by visual weight
- description: Core = weighted-digraph reverse traversal + path weight multiplication + control-rule decision — this is what actually solves the controller. Supporting: Union-Find (concert parties), Tarjan SCC (cross-holding cycles), DFS path enumeration (look-through), degree-style centrality (control hubs). Judgment: this is the standard ownership look-through骨架; the supporting algorithms each remove one ambiguity.

### 10 — Look-through computation
- title: "How a look-through stake is computed"
- type: content | role: supporting | rhythm: valley
- layout: left title band + right content
- visual: L1 SVG worked example (100% × 30% × 30% = 9%); L2 formula lines
- visual_role: evidence
- density: ~180 words / 1 L1 / whitespace ~26%
- anti_pattern: no opaque formula dump; every symbol needs a plain-language gloss
- description: Enumerate all simple paths from top controller to target (DFS with cycle guard); multiply edge weights along each path (dilution); sum across paths (multiple chains) — the maximum-product path is the control chain. Control rule: >50% absolute, else ≥15% and ≥1.25× second-largest as relative control, else concert-party aggregate, else widely held.

### 11 — Solved results
- title: "What the graph actually solved"
- type: content | role: hero | rhythm: peak
- layout: chart + insight
- visual: L1 horizontal bar chart of look-through % for 4 representative companies; L2 insight callout
- visual_role: anchor
- density: ~150 words / 1 chart / whitespace ~28%
- anti_pattern: no equal KPI cards; bars must be the visual focus, with the insight as a single callout
- description: Yansab → Saudi government 34.8% (via Aramco→SABIC chain); FAB → Abu Dhabi government 55.6%; Aldar → Abu Dhabi government 54.55%; Zain KSA → Omani royal court (cross-border). Data + judgment: the top controllers are governments (Saudi 12 companies, Abu Dhabi 9, Qatar 7), showing control is concentrated at sovereign level even when the listed float looks dispersed.

### 12 — Interactive demo
- title: "From solved graph to interactive exploration"
- type: content | role: supporting | rhythm: valley
- layout: left big diagram + right text
- visual: L1 SVG demo wireframe (search panel + layered force graph + tabs); L2 feature list
- visual_role: evidence
- density: ~185 words / 1 L1 / whitespace ~25%
- anti_pattern: no screenshot dumped small in a corner; wireframe must occupy the left 60%
- description: Self-contained single HTML file, offline-ready. Select a company → see ultimate controller, gold animated control chain with % labels, penetration paths, direct shareholders, algorithm rules. Global network view adds country filtering and hover labels to solve label overlap. Judgment: the demo turns an abstract algorithm into a decision tool.

### 13 — Validation
- title: "Built to be trusted and extended"
- type: content | role: supporting | rhythm: valley
- layout: N-card row (3 cards)
- visual: L3 check icons per card
- visual_role: evidence
- density: ~230 words / 0 images / whitespace ~24%
- anti_pattern: cards must be non-trivial (≥ 60 words each); no filler checkmarks
- description: Three cards — Reproducibility (Python model emits JSON; HTML generated by injecting data into a template; all algorithms in one auditable script), Robustness (memoized recursion + cycle guard; jsdom interaction tests passed with zero runtime errors), Extensibility (swap in real disclosure feeds or OCR-extracted evidence as graph edges; bilingual EN/CN versions). Judgment: the pipeline is engineered for auditability, not a one-off chart.

### 14 — Ending
- title: "Evidence in, controller out"
- type: ending | role: hero | rhythm: peak
- layout: full-image + riding text
- visual: L1 abstract converged-graph motif (SVG), gold chain resolving to a single node; L3 closing tag
- visual_role: anchor
- density: ~40 words / 1 L1 / whitespace ~46%
- anti_pattern: no contact-details slide; no thin "thank you" alone
- description: Closing statement — "Turn scattered shareholding evidence into one computable control graph, and the ultimate controller becomes a graph query." One-line recap of the pipeline and an open invitation to plug in real data.
