import pandas as pd
import re
import numpy as np
from gensim.models import Word2Vec
from sklearn.metrics.pairwise import cosine_similarity

df = pd.read_csv("data/processed/text_analysis.csv")
df["lemmatized_text"] = df["lemmatized_text"].fillna("")

def tokenize_document(text):
    return re.findall(
        r"[a-z_][a-z0-9_]*(?:\.[a-z_][a-z0-9_]*)*|\d+[a-z]*",
        text.lower(),
    )

sentences = [
    tokenize_document(text)
    for text in df["lemmatized_text"]
    if text.strip()
]

total_sentences = len(sentences)
total_words = sum(len(sentence) for sentence in sentences)
unique_words = len({word for sentence in sentences for word in sentence})

print("documents:", len(df))
print("non-empty documents:", total_sentences)
print("total words:", total_words)
print("unique words:", unique_words)
print(sentences[0][:30])

model = Word2Vec(
    sentences=sentences,
    vector_size=100,
    window=5,
    min_count=2,
    workers=4,
    sg=1,
    epochs=100,
    seed=42,
)

print("vocabulary size:", len(model.wv))
print("vector size:", model.vector_size)
print("window size:", model.window)
print("training epochs:", model.epochs)
model.save("data/processed/arduino_word2vec.model")

test_words = [
    "arduino", "serial", "board", "pin",
    "sensor", "analog", "digital", "communication",
]

for word in test_words:
    print(f"\nword: {word}")
    if word in model.wv:
        similar_words = model.wv.most_similar(word, topn=5)
        for similar_word, score in similar_words:
            print(f"{similar_word}: {score:.4f}")
    else:
        print("word not found in vocabulary.")

def get_document_vector(tokens):
    vectors = [model.wv[word] for word in tokens if word in model.wv]
    if not vectors:
        return np.zeros(model.vector_size)
    return np.mean(vectors, axis=0)

document_vectors = np.array([
    get_document_vector(tokens)
    for tokens in sentences
])

test_queries = [
    "arduino uno r3 is not detected through USB",
    "arduino sketch upload failed",
    "arduino digital pin does not work",
]

for query in test_queries:
    query_tokens = tokenize_document(query)
    query_vector = get_document_vector(query_tokens)
    similarities = cosine_similarity(
        query_vector.reshape(1, -1),
        document_vectors,
    ).flatten()
    top_indices = similarities.argsort()[::-1][:3]
    print("\nquery:", query)
    print("top-3:")
    for index in top_indices:
        print(
            df.iloc[index]["title"],
            "| similarity:",
            round(similarities[index], 4),
        )