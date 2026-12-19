import pandas as pd
import re
import nltk
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import CountVectorizer

df = pd.read_csv("data/processed/text_analysis.csv")
print("Documents:", len(df))
stop_words = set(stopwords.words("english"))
custom_stop_words = {
    "arduino", "section", "overview",
    "link", "https", "http", "www"
}

stop_words.update(custom_stop_words)
def prepare_text(text):
    text = str(text).lower()
    tokens = re.findall(
        r"[a-z_][a-z0-9_]*(?:\.[a-z_][a-z0-9_]*)*",
        text
    )
    tokens = [
        token for token in tokens
        if token not in stop_words and len(token) > 1
    ]
    return " ".join(tokens)

df["topic_text"] = df["lemmatized_text"].apply(prepare_text)
df = df[df["topic_text"].str.strip() != ""]

vectorizer = CountVectorizer(
    max_df=0.90,
    min_df=2
)

document_term_matrix = vectorizer.fit_transform(df["topic_text"])
print("Documents after filtering:", len(df))
print("Vocabulary size:", len(vectorizer.get_feature_names_out()))
print("Matrix shape:", document_term_matrix.shape)


from sklearn.decomposition import LatentDirichletAllocation
lda_model = LatentDirichletAllocation(
    n_components=5,
    random_state=42,
    learning_method="batch",
    max_iter=20
)

lda_model.fit(document_term_matrix)

print("Number of topics:", lda_model.n_components)
print("Iterations:", lda_model.n_iter_)
print("Perplexity:", lda_model.perplexity(document_term_matrix))




feature_names = vectorizer.get_feature_names_out()

for topic_idx, topic in enumerate(lda_model.components_):
    top_word_indices = topic.argsort()[-10:][::-1]

    top_words = [
        feature_names[i]
        for i in top_word_indices
    ]

    print(f"\nTopic {topic_idx + 1}:")
    print(", ".join(top_words))


document_topic_matrix = lda_model.transform(document_term_matrix)
dominant_topics = document_topic_matrix.argmax(axis=1)
df["dominant_topic"] = dominant_topics + 1

print("\ntopic distribution")
topic_counts = df["dominant_topic"].value_counts().sort_index()
for topic, count in topic_counts.items():
    print(f"Topic {topic}: {count} documents")

for topic in sorted(df["dominant_topic"].unique()):
    examples = df[df["dominant_topic"] == topic]["title"].head(3)
    print(f"\nTopic {topic}:")
    for title in examples:
        print("-", title)



df["dominant_topic"] = dominant_topics + 1
df.to_csv(
    "data/processed/lda_document_topics.csv",
    index=False
)

topic_results = []
for topic_idx, topic in enumerate(lda_model.components_):
    top_word_indices = topic.argsort()[-10:][::-1]

    top_words = [
        feature_names[i]
        for i in top_word_indices
    ]

    topic_results.append({
        "topic": topic_idx + 1,
        "keywords": ", ".join(top_words)
    })

topic_df = pd.DataFrame(topic_results)

topic_df.to_csv(
    "data/processed/lda_topic_keywords.csv",
    index=False
)