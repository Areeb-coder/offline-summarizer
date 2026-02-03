"""CLI entry for TinyWorld summarization."""

import argparse

from .summarizer import TinyWorldSummarizer


def main():
    parser = argparse.ArgumentParser(description="TinyWorld summarizer")
    parser.add_argument("--text", type=str, required=True, help="Input text")
    parser.add_argument("--max-sentences", type=int, default=3)
    parser.add_argument("--max-chars", type=int, default=500)
    parser.add_argument("--mode", type=str, default="normal", choices=["precise", "normal", "detailed"])
    args = parser.parse_args()

    summarizer = TinyWorldSummarizer(common_vocab_path="data/common_5k.txt")
    result = summarizer.summarize(
        args.text, max_sentences=args.max_sentences, max_chars=args.max_chars, mode=args.mode
    )
    print(result["output"])
    print(
        f"\n[path={result['path']}, conf={result['confidence']}, latency_ms={result['latency_ms']}]"
    )


if __name__ == "__main__":
    main()
