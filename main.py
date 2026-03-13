"""Root runner for the PDF bot.

Run this file from the project root:
    .venv\Scripts\python main.py
"""

import argparse
from pathlib import Path

from src.rag_pipeline import run_rag


# Default PDF used when the user does not pass a custom file path.
DEFAULT_PDF_PATH = Path("data/raw/policy.pdf")


def prompt_for_question():
    # Ask the user for the single input this bot needs at runtime.
    question = input("Ask the PDF bot: ").strip()
    if not question:
        raise SystemExit("A question is required.")
    return question


def build_parser():
    parser = argparse.ArgumentParser(
        description="Run the PDF bot with one command from the project root."
    )
    parser.add_argument(
        "--pdf",
        default=str(DEFAULT_PDF_PATH),
        help="Path to the PDF file. Defaults to data/raw/policy.pdf.",
    )
    parser.add_argument(
        "--question",
        help="Question for the bot. If omitted, the script prompts once.",
    )
    parser.add_argument(
        "--allow-downloads",
        action="store_true",
        help="Allow model downloads if they are not already cached locally.",
    )
    parser.add_argument(
        "--reuse-existing-store",
        action="store_true",
        help="Reuse the saved vector store instead of rebuilding it.",
    )
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    pdf_path = Path(args.pdf)
    if not pdf_path.exists():
        parser.error(f"PDF not found: {pdf_path}")

    question = args.question if args.question else prompt_for_question()

    answer, docs = run_rag(
        file_path=str(pdf_path),
        question=question,
        local_files_only=not args.allow_downloads,
        reset_collection=not args.reuse_existing_store,
    )

    print("\nAnswer:")
    print(answer)
    print("\nTop Sources:")
    for index, doc in enumerate(docs[:4], start=1):
        source = doc.metadata.get("source", "unknown")
        page = doc.metadata.get("page", "unknown")
        print(f"{index}. {source} (page {page})")


if __name__ == "__main__":
    main()
