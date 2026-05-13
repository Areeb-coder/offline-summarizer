# TinyWorld Summarizer 🚀

<p align="center">
  <img src="docs/assets/banner.png" alt="TinyWorld Banner" width="100%">
</p>

<p align="center">
  <strong>A professional, offline-first, sub-10MB summarization engine with hybrid routing and section-aware heuristics.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python Version">
  <img src="https://img.shields.io/badge/Build-Passing-brightgreen?style=for-the-badge" alt="Build Status">
  <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey?style=for-the-badge" alt="Platform">
</p>

---

## 📖 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [Architecture](#-architecture)
- [Getting Started](#-getting-started)
- [Usage Guide](#-usage-guide)
- [Technical Deep Dive](#-technical-deep-dive)
- [Roadmap](#-roadmap)
- [Contributing](#-contributing)

---

## 🌟 Overview

**TinyWorld Summarizer** is a high-performance, lightweight summarization tool designed for privacy-conscious and resource-constrained environments. Unlike modern LLM-based solutions that require massive GPU clusters or cloud APIs, TinyWorld runs entirely on your local CPU with a footprint of less than 10MB.

It uses a **hybrid intelligence** approach, intelligently routing inputs between a "Fast-Path" (dictionary-based templates) and a "Deep-Path" (sophisticated heuristic extractive summarization) to deliver instant results without compromising on quality.

---

## ✨ Key Features

- 🔒 **Offline-First**: Zero external API dependencies. Your data never leaves your machine.
- ⚡ **Ultra Lightweight**: Optimized for speed and low memory usage (sub-10MB).
- 🧠 **Hybrid Routing Engine**: Automatically selects the best summarization strategy based on input complexity.
- 📑 **Section-Aware Heuristics**: Intelligently identifies document structure, headings, and paragraphs to maintain context.
- 🎯 **Advanced Scoring**: A multi-factor scoring algorithm combining:
  - Keyword density & Frequency analysis
  - Sentence position weighting
  - Jaccard similarity for continuity
  - Dialogue and quote detection
- 🌐 **Multi-Interface Support**: Seamlessly switch between CLI, a premium Web Dashboard, and a Python API.
- 🛠️ **Zero-Dependency Core**: Built using pure Python standard libraries for maximum portability.

---

## 🖼️ Dashboard Preview

<p align="center">
  <img src="docs/assets/dashboard.png" alt="TinyWorld Dashboard" width="90%">
</p>

---

## 🏗️ Architecture

TinyWorld is built on a modular, event-driven architecture that prioritizes transparency and extensibility.

### System Flow
1. **Ingestion**: Validation and normalization of raw input.
2. **Preprocessing**: Language detection, tokenization, and complexity scoring.
3. **Routing**: Decisions made by the `RouteDecision` engine to choose between `FastPath` or `HeuristicPath`.
4. **Summarization**:
   - `FastPath`: Instant response using template hooks.
   - `HeuristicPath`: Multi-pass extractive scoring.
5. **Output**: Formatted response via CLI, Web, or API.

> [!TIP]
> You can explore the full codebase dependency graph in [graphify-out/graph.html](graphify-out/graph.html).

---

## 🚀 Getting Started

### Prerequisites
- **Python 3.8+** (No external packages required for core functionality)

### Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/Areeb-coder/offline-summarizer.git
   cd offline-summarizer
   ```

2. (Optional) Initialize the environment:
   ```bash
   python -m venv venv
   # Windows
   .\venv\Scripts\activate
   # Linux/macOS
   source venv/bin/activate
   ```

---

## 🛠️ Usage Guide

### 1. Web Dashboard (Recommended)
Launch the premium web interface for a visual summarization experience:
```bash
python -m tinyworld.webapp
```
Open `http://localhost:8080` in your browser.

### 2. Command Line Interface (CLI)
For quick terminal-based summarization:
```bash
python -m tinyworld.cli --text "Your long text here" --max-sentences 3
```

### 3. Demo Script
Run the built-in demo to see the summarizer in action across various test cases:
```bash
python -m examples.demo
```

### 4. Python API
Integrate TinyWorld directly into your Python projects:
```python
from tinyworld.summarizer import TinyWorldSummarizer

summarizer = TinyWorldSummarizer()
result = summarizer.summarize("Your long document content...")
print(result)
```

---

## 🔬 Technical Deep Dive

### Heuristic Scoring Algorithm
The core engine (`heuristic.py`) uses a sophisticated scoring model:
$$Score(s) = W_{pos} + W_{density} + W_{marker} + W_{dialogue} + W_{continuity}$$

- **Position Weight ($W_{pos}$)**: Favors sentences at the start of sections.
- **Density ($W_{density}$)**: Calculates keyword frequency relative to the document.
- **Marker Bonus ($W_{marker}$)**: Identifies transitional phrases (e.g., "however", "consequently").
- **Continuity ($W_{continuity}$)**: Uses Jaccard overlap between adjacent sentences to ensure flow.

---

## 🗺️ Roadmap

- [ ] **Neural Integration**: Transition from neural stubs to quantized ONNX models.
- [ ] **Multi-Language Support**: Expand heuristic scoring beyond English.
- [ ] **Batch Processing**: CLI support for folder-wide summarization.
- [ ] **Export Options**: PDF and Markdown export from the Web UI.

---

## 🤝 Contributing

Contributions are welcome! Whether it's bug fixes, feature requests, or documentation improvements:
1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request


