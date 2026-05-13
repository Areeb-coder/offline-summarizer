# Graph Report - Codex AI  (2026-05-13)

## Corpus Check
- 14 files · ~4,258 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 125 nodes · 176 edges · 11 communities (10 shown, 1 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 7 edges (avg confidence: 0.54)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1faf4979`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- [[_COMMUNITY_Community 0|Community 0]]
- [[_COMMUNITY_Community 1|Community 1]]
- [[_COMMUNITY_Community 2|Community 2]]
- [[_COMMUNITY_Community 3|Community 3]]
- [[_COMMUNITY_Community 4|Community 4]]
- [[_COMMUNITY_Community 5|Community 5]]
- [[_COMMUNITY_Community 6|Community 6]]
- [[_COMMUNITY_Community 7|Community 7]]
- [[_COMMUNITY_Community 8|Community 8]]
- [[_COMMUNITY_Community 9|Community 9]]
- [[_COMMUNITY_Community 10|Community 10]]

## God Nodes (most connected - your core abstractions)
1. `TinyWorldSummarizer` - 11 edges
2. `InputIngestionLayer` - 10 edges
3. `ComplexityScorer` - 7 edges
4. `select_sentences()` - 6 edges
5. `select_sentences_mode()` - 6 edges
6. `FastPath` - 5 edges
7. `NeuralSummarizer` - 5 edges
8. `LanguageDetector` - 5 edges
9. `Handler` - 5 edges
10. `renderSummary()` - 5 edges

## Surprising Connections (you probably didn't know these)
- `main()` --calls--> `TinyWorldSummarizer`  [INFERRED]
  examples/demo.py → tinyworld/summarizer.py
- `main()` --calls--> `TinyWorldSummarizer`  [EXTRACTED]
  tinyworld/cli.py → tinyworld/summarizer.py
- `TinyWorldSummarizer` --uses--> `InputIngestionLayer`  [INFERRED]
  tinyworld/summarizer.py → tinyworld/input_ingestion.py
- `TinyWorldSummarizer` --uses--> `NeuralSummarizer`  [INFERRED]
  tinyworld/summarizer.py → tinyworld/neural_stub.py
- `Handler` --uses--> `TinyWorldSummarizer`  [INFERRED]
  tinyworld/webapp.py → tinyworld/summarizer.py

## Communities (11 total, 1 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.06
Nodes (28): a, blob, cacheMode, charCount, confidenceBadge, copyBtn, ctaGo, ctaText (+20 more)

### Community 1 - "Community 1"
Cohesion: 0.14
Nodes (8): main(), Demo for TinyWorld summarization., FastPath, ComplexityScorer, LanguageDetector, load_common_vocab(), Preprocessing: light language detection, tokenization, and complexity scoring., TinyWorldSummarizer

### Community 2 - "Community 2"
Cohesion: 0.27
Nodes (14): extract_sections(), _is_heading(), _jaccard(), join_sentences(), Extractive heuristic summarizer., _sectionize(), select_sentences(), select_sentences_mode() (+6 more)

### Community 3 - "Community 3"
Cohesion: 0.18
Nodes (8): main(), CLI entry for TinyWorld summarization., Fast-path components: dictionary + template hooks., TinyWorld summarization package., decide_route(), Routing logic for TinyWorld summarization., RouteDecision, High-level summarization pipeline.

### Community 4 - "Community 4"
Cohesion: 0.26
Nodes (5): Exception, InputIngestionLayer, NormalizedInput, Input ingestion with validation and normalization., ValidationError

### Community 5 - "Community 5"
Cohesion: 0.25
Nodes (7): code:powershell (python -m examples.demo), code:powershell (python -m tinyworld.cli --text "Your text here" --max-senten), code:powershell (python -m tinyworld.webapp), Goals, Notes, Quick Start, Structure

### Community 6 - "Community 6"
Cohesion: 0.29
Nodes (3): SimpleHTTPRequestHandler, Handler, Local web server for TinyWorld UI + API (offline).

### Community 7 - "Community 7"
Cohesion: 0.4
Nodes (3): NeuralOutput, NeuralSummarizer, Neural model stub for future integration.

### Community 8 - "Community 8"
Cohesion: 0.4
Nodes (6): $(), escapeHtml(), highlightKeywords(), renderSummary(), runSummarize(), showView()

### Community 9 - "Community 9"
Cohesion: 0.67
Nodes (3): estimateTokens(), loadCache(), updateCounts()

## Knowledge Gaps
- **46 isolated node(s):** `Demo for TinyWorld summarization.`, `CLI entry for TinyWorld summarization.`, `Configuration defaults for TinyWorld summarization.`, `Fast-path components: dictionary + template hooks.`, `Extractive heuristic summarizer.` (+41 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TinyWorldSummarizer` connect `Community 1` to `Community 2`, `Community 3`, `Community 4`, `Community 6`, `Community 7`?**
  _High betweenness centrality (0.146) - this node is a cross-community bridge._
- **Why does `InputIngestionLayer` connect `Community 4` to `Community 1`?**
  _High betweenness centrality (0.068) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `TinyWorldSummarizer` (e.g. with `InputIngestionLayer` and `LanguageDetector`) actually correct?**
  _`TinyWorldSummarizer` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Demo for TinyWorld summarization.`, `CLI entry for TinyWorld summarization.`, `Configuration defaults for TinyWorld summarization.` to the rest of the system?**
  _46 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.06 - nodes in this community are weakly interconnected._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.14 - nodes in this community are weakly interconnected._