import pandas as pd
import re
from collections import Counter
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
df = pd.read_csv("data/processed/documentation.csv")
def tokenize(text):
    text = str(text).lower()
    tokens = re.findall(
        r"[a-z_][a-z0-9_]*(?:\.[a-z_][a-z0-9_]*)*|\d+(?:\.\d+)?[a-z]*",
        text
    )

    return tokens
sample_text = df.loc[0, "cleaned_text"]
sample_tokens = tokenize(sample_text)

print("Document title:", df.loc[0, "title"])
print(sample_tokens[:30])
print("\nTotal tokens:", len(sample_tokens))
technical_examples = [
    "analogRead",
    "Serial.begin",
    "pinMode",
    "A0",
    "5V",
    "9600"
]

for example in technical_examples:
    print(example, "->", tokenize(example))
    
df["tokens"] = df["cleaned_text"].apply(tokenize)
df["token_count"] = df["tokens"].apply(len)

print("Total documents:", len(df))
print("Total tokens:", df["token_count"].sum())
print("Average tokens per document:", round(df["token_count"].mean(), 2))
print("Minimum tokens:", df["token_count"].min())
print("Maximum tokens:", df["token_count"].max())
print("\nTOP 5 DOCUMENTS BY TOKEN COUNT")

print(
    df[["title", "token_count"]]
    .sort_values(by="token_count", ascending=False)
    .head(5)
    .to_string(index=False)
)

all_tokens = []
for tokens in df["tokens"]:
    all_tokens.extend(tokens)
word_frequency = Counter(all_tokens)
print("\nTOP 30 MOST FREQUENT TOKENS")

for word, frequency in word_frequency.most_common(30):
    print(f"{word}: {frequency}")
print("\nUNIQUE TOKENS:", len(word_frequency))



stop_words = set(stopwords.words("english"))
filtered_tokens = [
    token for token in all_tokens
    if token not in stop_words
]
filtered_frequency = Counter(filtered_tokens)
print("Original tokens:", len(all_tokens))
print("Filtered tokens:", len(filtered_tokens))
print("Removed tokens:", len(all_tokens) - len(filtered_tokens))
print("Remaining unique tokens:", len(filtered_frequency))
for word, frequency in filtered_frequency.most_common(30):
    print(f"{word}: {frequency}")

noise_tokens = {
    "section",
    "link",
    "overview",
    "https",
    "http",
    "www",
    "en",
    "ends"
}

analysis_tokens = [
    token for token in filtered_tokens
    if token not in noise_tokens
    and not token.startswith("www.")
]

analysis_frequency = Counter(analysis_tokens)
print("Tokens before cleaning:", len(filtered_tokens))
print("Tokens after cleaning:", len(analysis_tokens))
print("Removed tokens:", len(filtered_tokens) - len(analysis_tokens))

for word, frequency in analysis_frequency.most_common(30):
    print(f"{word}: {frequency}")


lemmatizer = WordNetLemmatizer()
def lemmatize_tokens(tokens):
    technical_patterns = (
        "analogread",
        "digitalwrite",
        "digitalread",
        "analogwrite",
        "pinmode",
        "serial.",
        "wire.",
        "spi.",
    )

    result = []
    for token in tokens:
        if (
            token.startswith(technical_patterns)
            or token[0].isdigit()
            or "_" in token
        ):
            result.append(token)
        else:
            result.append(lemmatizer.lemmatize(token))
    return result


lemmatized_tokens = lemmatize_tokens(analysis_tokens)
lemmatized_frequency = Counter(lemmatized_tokens)

print("Tokens before lemmatization:", len(analysis_tokens))
print("Tokens after lemmatization:", len(lemmatized_tokens))
print("Unique tokens before:", len(set(analysis_tokens)))
print("Unique tokens after:", len(set(lemmatized_tokens)))


for word, frequency in lemmatized_frequency.most_common(30):
    print(f"{word}: {frequency}")

df["lemmatized_tokens"] = df["tokens"].apply(
    lambda tokens: lemmatize_tokens([
        token for token in tokens
        if token not in stop_words
        and token not in noise_tokens
    ])
)

df["lemmatized_text"] = df["lemmatized_tokens"].apply(
    lambda tokens: " ".join(tokens)
)
analysis_df = df[
    [
        "id",
        "title",
        "category",
        "source_url",
        "lemmatized_text",
        "token_count"
    ]
].copy()

from pathlib import Path
output_dir = Path("data/processed")
output_dir.mkdir(parents=True, exist_ok=True)
output_path = output_dir / "text_analysis.csv"
analysis_df.to_csv(output_path, index=False, encoding="utf-8")

print("File:", output_path)
print("Documents:", len(analysis_df))
print("Columns:", list(analysis_df.columns))
print("Empty texts:", analysis_df["lemmatized_text"].eq("").sum())
print("Duplicate IDs:", analysis_df["id"].duplicated().sum())
