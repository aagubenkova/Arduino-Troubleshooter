import pandas as pd
import re
import html
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class DocumentRetriever:
    def __init__(self):
        self.df = pd.read_csv("data/processed/documentation.csv")
        required_columns = {"title", "category", "cleaned_text", "source_url"}
        missing_columns = required_columns - set(self.df.columns)
        if missing_columns:
            raise ValueError(f"missing required columns: {missing_columns}")
        if self.df.empty:
            raise ValueError("the documentation dataset is empty.")

        self.stop_words = set(stopwords.words("english"))
        self.lemmatizer = WordNetLemmatizer()
        self.noise_tokens = {
            "section", "link", "overview",
            "https", "http", "www", "en", "ends",
        }
        self.generic_tokens = {
            "arduino", "uno", "r3",
            "board", "computer", "problem", "issue",
        }

        self.scenario_source_priorities = {
            "USB_NO_PORT": {
                "troubleshooting-sketches": 0.15,
                "ide-v2-uploading-a-sketch": 0.05,
            },
            "UPLOAD_FAILURE": {
                "ide-v2-uploading-a-sketch": 0.15,
                "troubleshooting-sketches": 0.05,
            },
            "WRONG_BOARD_SELECTION": {
                "ide-v2-uploading-a-sketch": 0.15,
            },
            "LINUX_PERMISSION": {
                "ide-v2-uploading-a-sketch": 0.15,
                "troubleshooting-sketches": 0.05,
            },
        }

        self.scenario_anchors = {
            "USB_NO_PORT": {
                "usb", "port", "detect", "detected",
                "recognize", "recognized", "driver",
                "restart", "device", "serial",
                "macos", "windows", "linux",
                "information", "ide",
            },
            "UPLOAD_FAILURE": {
                "upload", "port", "select",
                "compile", "compilation",
                "verify", "error", "programmer",
                "permission", "board",
            },
            "WRONG_BOARD_SELECTION": {
                "select", "board", "uno",
                "configuration", "port", "ide",
            },
            "LINUX_PERMISSION": {
                "permission", "denied", "linux",
                "dialout", "serial", "port",
                "device", "access",
            },
        }

        self.action_terms = {
            "check", "select", "restart",
            "verify", "install", "appear",
            "detect", "detected", "recognize",
            "recognized", "missing", "permission",
            "upload", "compile", "compilation",
            "failed", "error", "respond",
        }

        self.diagnostic_phrases = {
            "USB_NO_PORT": [
                "not detected",
                "not automatically detected",
                "not recognized",
                "does not appear",
                "doesn't appear",
                "port doesn't appear",
                "port does not appear",
                "if your port doesn't appear",
                "restart the ide",
                "select the port",
                "device manager",
            ],
            "UPLOAD_FAILURE": [
                "upload error",
                "upload failed",
                "error message",
                "programmer is not responding",
                "select the board",
                "select the port",
                "compilation error",
                "failed uploading",
            ],
            "WRONG_BOARD_SELECTION": [
                "select the board",
                "wrong board",
                "board selection",
                "select other board",
            ],
            "LINUX_PERMISSION": [
                "permission denied",
                "dialout",
                "serial port permissions",
                "access to the serial port",
            ],
        }

        self.df["cleaned_text"] = self.df["cleaned_text"].fillna("").astype(str)
        self.df["search_text"] = self.df["cleaned_text"].apply(self.preprocess_query)
        self.df = self.df[self.df["search_text"].str.strip() != ""].reset_index(drop=True)
        if self.df.empty:
            raise ValueError("no documents contain searchable text.")

        self.vectorizer = TfidfVectorizer(lowercase=True, max_features=5000)
        self.tfidf_matrix = self.vectorizer.fit_transform(self.df["search_text"])

    def tokenize(self, text):
        text = str(text).lower()
        return re.findall(
            r"[a-z_][a-z0-9_]*(?:\.[a-z_][a-z0-9_]*)*|\d+(?:\.\d+)?[a-z]*",
            text,
        )

    def preprocess_query(self, text):
        tokens = self.tokenize(text)
        result = []
        technical_patterns = (
            "analogread", "digitalwrite", "digitalread",
            "analogwrite", "pinmode", "serial.",
            "wire.", "spi.",
        )
        for token in tokens:
            if token in self.stop_words or token in self.noise_tokens:
                continue
            if token.startswith(technical_patterns) or token[0].isdigit() or "_" in token:
                result.append(token)
            else:
                result.append(self.lemmatizer.lemmatize(token))
        return " ".join(result)

    def clean_markdown(self, text):
        text = html.unescape(str(text))
        text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
        text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
        text = re.sub(r"`([^`]*)`", r"\1", text)
        text = text.replace("**", "")
        text = text.replace("__", "")
        text = text.replace("*", "")
        text = text.replace("_", " ")
        text = re.sub(r"^\s{0,3}#{1,6}\s*", "", text, flags=re.MULTILINE)
        text = re.sub(r"<[^>]+>", " ", text)
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def split_sentences(self, text):
        candidates = []
        for line in str(text).splitlines():
            line = self.clean_markdown(line)
            line = re.sub(r"^\s*(?:[-*+]\s+|\d+[.)]\s+)", "", line)
            if not line:
                continue
            sentences = re.split(r"(?<=[.!?])\s+", line)
            for sentence in sentences:
                sentence = sentence.strip()
                if len(sentence) < 15:
                    continue
                candidates.append(sentence)
        return candidates

    def detect_operating_system(self, query):
        query = str(query).lower()
        if "windows" in query:
            return "windows"
        if "macos" in query or "mac os" in query or "os x" in query:
            return "macos"
        if "linux" in query:
            return "linux"
        return None

    def is_platform_mismatch(self, sentence, operating_system):
        if operating_system is None:
            return False
        sentence = sentence.lower()
        platform_patterns = {
            "windows": r"\bwindows\b",
            "macos": r"\bmacos\b|\bmac os\b|\bos x\b",
            "linux": r"\blinux\b",
        }
        mentioned_platforms = {
            platform
            for platform, pattern in platform_patterns.items()
            if re.search(pattern, sentence)
        }
        if not mentioned_platforms:
            return False
        return operating_system not in mentioned_platforms

    def score_evidence(self, sentence, query, scenario_id=None):
        processed_sentence = self.preprocess_query(sentence)
        processed_query = self.preprocess_query(query)
        sentence_tokens = set(processed_sentence.split())
        query_tokens = set(processed_query.split())
        query_tokens -= self.generic_tokens
        anchors = self.scenario_anchors.get(scenario_id, set())
        if anchors:
            important_query_tokens = query_tokens & anchors
            if not important_query_tokens:
                important_query_tokens = query_tokens
        else:
            important_query_tokens = query_tokens
        if not important_query_tokens:
            return 0.0

        overlap = len(important_query_tokens.intersection(sentence_tokens))
        overlap_score = min(overlap / min(4, len(important_query_tokens)), 1.0)
        action_matches = len(sentence_tokens.intersection(self.action_terms))
        action_score = min(action_matches / 3, 1.0)
        sentence_lower = sentence.lower()
        phrases = self.diagnostic_phrases.get(scenario_id, [])
        phrase_match = any(phrase in sentence_lower for phrase in phrases)
        phrase_score = 0.20 if phrase_match else 0.0
        score = 0.55 * overlap_score + 0.25 * action_score + phrase_score

        introductory_phrases = [
            "in this tutorial",
            "there are several examples",
            "here you will find",
            "in this section",
            "this example demonstrates",
        ]
        if any(phrase in sentence_lower for phrase in introductory_phrases):
            score *= 0.20
        return min(score, 1.0)

    def _extract_best_evidence(self, text, query, scenario_id=None, max_length=350):
        sentences = self.split_sentences(text)
        operating_system = self.detect_operating_system(query)
        best_sentence = ""
        best_score = 0.0
        for sentence in sentences:
            if self.is_platform_mismatch(sentence, operating_system):
                continue
            score = self.score_evidence(sentence, query, scenario_id)
            if score > best_score:
                best_score = score
                best_sentence = sentence
        minimum_evidence_score = 0.30
        if not best_sentence or best_score < minimum_evidence_score:
            return "no strong diagnostic fragment found.", round(best_score, 4)
        if len(best_sentence) > max_length:
            best_sentence = best_sentence[:max_length].rsplit(" ", 1)[0] + "..."
        return best_sentence, round(best_score, 4)

    def extract_evidence(self, text, query, max_length=350, scenario_id=None):
        snippet, _ = self._extract_best_evidence(text, query, scenario_id, max_length)
        return snippet

    def get_source_priority(self, title, query, scenario_id=None):
        if scenario_id in self.scenario_source_priorities:
            priorities = self.scenario_source_priorities[scenario_id]
            return priorities.get(title, 0.0)
        query = str(query).lower()
        if title == "troubleshooting-sketches":
            if any(word in query for word in ["usb", "port", "driver", "detected", "connection"]):
                return 0.15
        if title == "ide-v2-uploading-a-sketch":
            if any(word in query for word in ["upload", "board", "compile", "permission"]):
                return 0.15
        return 0.0

    def assess_diagnostic_relevance(self, evidence_score):
        if evidence_score >= 0.65:
            return "high"
        if evidence_score >= 0.35:
            return "medium"
        return "low"

    def search(self, query, top_k=5, scenario_id=None):
        if not str(query).strip():
            return []
        processed_query = self.preprocess_query(query)
        if not processed_query.strip():
            return []
        query_vector = self.vectorizer.transform([processed_query])
        similarities = cosine_similarity(query_vector, self.tfidf_matrix).flatten()
        results = []
        for index, similarity in enumerate(similarities):
            if similarity <= 0:
                continue
            document = self.df.iloc[index]
            title = document["title"]
            priority_boost = self.get_source_priority(title, query, scenario_id)
            evidence_snippet, evidence_score = self._extract_best_evidence(
                document["cleaned_text"], query, scenario_id
            )
            evidence_boost = evidence_score * 0.10
            ranking_score = float(similarity) + priority_boost + evidence_boost
            results.append({
                "title": title,
                "category": document["category"],
                "similarity": round(float(similarity), 4),
                "priority_boost": round(priority_boost, 4),
                "evidence_score": evidence_score,
                "evidence_boost": round(evidence_boost, 4),
                "ranking_score": round(ranking_score, 4),
                "diagnostic_relevance": self.assess_diagnostic_relevance(evidence_score),
                "evidence_snippet": evidence_snippet,
                "source_url": document["source_url"],
            })
        results.sort(
            key=lambda item: (item["ranking_score"], item["evidence_score"]),
            reverse=True,
        )
        return results[:top_k]

if __name__ == "__main__":
    retriever = DocumentRetriever()
    test_cases = [
        {
            "scenario_id": "USB_NO_PORT",
            "query": "arduino uno r3 USB connection macOS board not detected serial port unavailable",
        },
        {
            "scenario_id": "UPLOAD_FAILURE",
            "query": "arduino uno r3 sketch upload failed board selection serial port compilation error",
        },
    ]
    for test_case in test_cases:
        query = test_case["query"]
        scenario_id = test_case["scenario_id"]
        print("\n" + "=" * 70)
        print("scenario:", scenario_id)
        print("query:", query)
        results = retriever.search(query, top_k=5, scenario_id=scenario_id)
        for number, result in enumerate(results, start=1):
            print(f"\ndocument {number}")
            print("title:", result["title"])
            print("category:", result["category"])
            print("similarity:", result["similarity"])
            print("priority boost:", result["priority_boost"])
            print("evidence score:", result["evidence_score"])
            print("evidence boost:", result["evidence_boost"])
            print("ranking score:", result["ranking_score"])
            print("diagnostic relevance:", result["diagnostic_relevance"])
            print("evidence:", result["evidence_snippet"])
            print("source:", result["source_url"])