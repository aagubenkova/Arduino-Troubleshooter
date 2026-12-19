import json
from pathlib import Path
from collections import Counter
import re
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = PROJECT_DIR / "data" / "raw" / "arduino_docs.json"
def inspect_dataset(documents):
    print(f"Total documents: {len(documents)}")
    required_fields = [
        "id",
        "title",
        "text",
        "source_url",
        "format"
    ]

    missing_fields = Counter()
    empty_texts = 0
    word_counts = []

    for document in documents:
        for field in required_fields:
            if not document.get(field):
                missing_fields[field] += 1
        text = document.get("text", "")
        if not text.strip():
            empty_texts += 1
        word_counts.append(len(text.split()))

    print(f"\nEmpty documents: {empty_texts}")
    print("\nMissing fields:")
    for field in required_fields:
        print(f"{field}: {missing_fields[field]}")

    formats = Counter(
        document.get("format", "unknown")
        for document in documents
    )
    print("\nDocument formats:")
    for file_format, count in formats.items():
        print(f"{file_format}: {count}")
    categories = Counter(
        document.get("category", "Uncategorized")
        for document in documents
    )
    print("\nDocument categories:")
    for category, count in categories.items():
        print(f"{category}: {count}")
    if word_counts:
        average_words = sum(word_counts) / len(word_counts)
        print(f"Average words per document: {average_words:.2f}")
        print(f"Shortest document: {min(word_counts)} words")
        print(f"Longest document: {max(word_counts)} words")

def inspect_text_samples(documents):
    short_documents = sorted(
        documents,
        key=lambda doc: len(doc.get("text", "").split())
    )
    for document in short_documents[:5]:
        word_count = len(document.get("text", "").split())
        print(f"\nTitle: {document['title']}")
        print(f"Words: {word_count}")
        print(f"Format: {document['format']}")
        print(f"Path: {document.get('repo_path', 'Unknown')}")
        print(f"Text: {document['text'][:500]}")

    for file_format in [".md", ".adoc"]:
        sample = next(
            (
                doc for doc in documents
                if doc.get("format") == file_format
            ),
            None
        )

        if sample:
            print(f"\nFormat: {file_format}")
            print(f"Title: {sample['title']}")
            print(sample["text"][:700])

def inspect_front_matter(documents):
    front_matter_count = 0
    empty_after_removal = 0

    for document in documents:
        text = document.get("text", "").strip()
        if text.startswith("---"):
            parts = text.split("---", 2)

            if len(parts) == 3:
                front_matter_count += 1
                main_text = parts[2].strip()
                if not main_text:
                    empty_after_removal += 1
    print(f"Documents with front matter: {front_matter_count}")
    print(f"Empty after front matter removal: {empty_after_removal}")

def separate_metadata(documents):
    prepared_documents = []
    for document in documents:
        prepared_document = document.copy()
        lines = document["text"].splitlines()
        metadata_raw = ""
        cleaned_text = document["text"]
        if lines and lines[0].strip() == "---":
            for i in range(1, len(lines)):
                if lines[i].strip() == "---":
                    metadata_raw = "\n".join(lines[1:i])
                    cleaned_text = "\n".join(lines[i + 1:]).strip()
                    break
        prepared_document["metadata_raw"] = metadata_raw
        prepared_document["cleaned_text"] = cleaned_text
        prepared_documents.append(prepared_document)
    return prepared_documents

def inspect_empty_documents(documents):
    empty_documents = [
        doc for doc in documents
        if not doc["cleaned_text"].strip()
    ]
    print(f"Total: {len(empty_documents)}")
    for document in empty_documents:
        print(f"\nID: {document['id']}")
        print(f"Title: {document['title']}")
        print(f"Category: {document['category']}")
        print(f"Format: {document['format']}")
        print(f"Path: {document['repo_path']}")
        print(f"Metadata: {document['metadata_raw']}")

def normalize_text(text):
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")
    lines = [line.rstrip() for line in text.split("\n")]
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def prepare_documents(documents):
    prepared_documents = separate_metadata(documents)
    final_documents = []
    for document in prepared_documents:
        cleaned_text = normalize_text(
            document["cleaned_text"]
        )
        if not cleaned_text:
            continue
        prepared_document = document.copy()
        prepared_document["cleaned_text"] = cleaned_text
        final_documents.append(prepared_document)
    return final_documents

def save_dataset(documents):
    df = pd.DataFrame(documents)
    duplicate_count = df["cleaned_text"].duplicated().sum()
    output_file = (
        PROJECT_DIR / "data" / "processed" / "documentation.csv"
    )
    output_file.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_file, index=False, encoding="utf-8-sig")
    print(f"Total documents: {len(df)}")
    print(f"Exact duplicate texts: {duplicate_count}")
    print(f"Saved to: {output_file}")
    print("\nCategory distribution:")
    print(df["category"].value_counts().to_string())

def verify_saved_dataset():
    input_file = (
        PROJECT_DIR / "data" / "processed" / "documentation.csv"
    )
    df = pd.read_csv(input_file, encoding="utf-8-sig")
    required_columns = [
        "id",
        "title",
        "category",
        "text",
        "cleaned_text",
        "metadata_raw",
        "source_url",
        "format"
    ]

    print(f"Rows: {len(df)}")
    print(f"Columns: {len(df.columns)}")
    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    print(f"Missing columns: {len(missing_columns)}")
    print(f"Empty texts: {df['cleaned_text'].isna().sum()}")
    print(f"Duplicate IDs: {df['id'].duplicated().sum()}")
    print("\nColumn names:")
    print(df.columns.tolist())

def main():
    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        documents = json.load(file)
    final_documents = prepare_documents(documents)
    save_dataset(final_documents)
    verify_saved_dataset()
if __name__ == "__main__":
    main()