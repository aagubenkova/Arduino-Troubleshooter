import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

# Load processed documentation
df = pd.read_csv("data/processed/text_analysis.csv")

# Initialize TF-IDF vectorizer
vectorizer = TfidfVectorizer(
    lowercase=True,
    max_features=5000
)

# Transform documents into TF-IDF vectors
tfidf_matrix = vectorizer.fit_transform(
    df["lemmatized_text"].fillna("")
)

# Display model statistics
print("TF-IDF MODEL SUMMARY")
print("Documents:", tfidf_matrix.shape[0])
print("Features:", tfidf_matrix.shape[1])
print("Matrix shape:", tfidf_matrix.shape)
print("Non-zero values:", tfidf_matrix.nnz)

# Display sample vocabulary
print("\nFIRST 20 FEATURES")

features = vectorizer.get_feature_names_out()

print(features[:20])



from sklearn.metrics.pairwise import cosine_similarity

# Calculate document similarity
similarity_matrix = cosine_similarity(tfidf_matrix)

print("\nCOSINE SIMILARITY SUMMARY")
print("Matrix shape:", similarity_matrix.shape)

# Find the most similar document pairs
similarity_pairs = []

for i in range(len(df)):
    for j in range(i + 1, len(df)):
        similarity_pairs.append(
            (i, j, similarity_matrix[i, j])
        )

similarity_pairs.sort(
    key=lambda x: x[2],
    reverse=True
)

print("\nTOP 10 MOST SIMILAR DOCUMENT PAIRS")

for i, j, score in similarity_pairs[:10]:
    print(
        f"{df.iloc[i]['title']} <-> "
        f"{df.iloc[j]['title']}: {score:.4f}"
    )


# Test document retrieval with a troubleshooting query
query = (
    "Arduino Uno is not detected by the computer "
    "when connected through USB"
)

# Transform the query using the existing TF-IDF model
query_vector = vectorizer.transform([query])

# Calculate similarity between the query and all documents
query_similarity = cosine_similarity(
    query_vector,
    tfidf_matrix
).flatten()

# Get the five most relevant documents
top_indices = query_similarity.argsort()[::-1][:5]

print("\nTROUBLESHOOTING QUERY")
print(query)

print("\nTOP 5 RELEVANT DOCUMENTS")

for index in top_indices:
    print(
        f"{df.iloc[index]['title']} | "
        f"Similarity: {query_similarity[index]:.4f}"
    )
    print("Source:", df.iloc[index]["source_url"])
    print()


# Inspect the content of the top-ranked document
import pandas as pd

documents = pd.read_csv(
    "data/processed/documentation.csv"
)

document = documents[
    documents["title"] == "getting-started"
]

if not document.empty:
    print("\nTOP RESULT CONTENT")
    print(document.iloc[0]["cleaned_text"][:2000])
else:
    print("Document not found.")
    
    
    
test_queries = [
    "Arduino Uno R3 is not detected through USB",
    "Arduino sketch upload failed",
    "Arduino digital pin does not work"
]

for query in test_queries:
    query_vector = vectorizer.transform([query])

    similarities = cosine_similarity(
        query_vector,
        tfidf_matrix
    ).flatten()

    top_indices = similarities.argsort()[::-1][:3]

    print("\nQUERY:", query)
    print("TOP 3 RESULTS:")

    for index in top_indices:
        print(
            df.iloc[index]["title"],
            "| Similarity:",
            round(similarities[index], 4)
        )