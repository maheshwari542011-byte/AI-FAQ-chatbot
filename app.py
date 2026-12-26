"""
AI-Powered FAQ Chatbot - Flask Backend
--------------------------------------
This backend loads an FAQ dataset from JSON, preprocesses questions using NLTK
(lowercase conversion, tokenization, and stop-word removal), vectorizes them
using TF-IDF, and uses Cosine Similarity to find the closest matching answer.
"""

import json
import os
import re
from typing import Any

import nltk
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FAQ_FILE_PATH = os.path.join(BASE_DIR, "faq_data.json")
SIMILARITY_THRESHOLD = 0.22  # Minimum cosine similarity required to return an FAQ answer

FALLBACK_MESSAGE = (
    "I'm sorry, I couldn't find a close match for that question in my knowledge base. "
    "Try asking about Artificial Intelligence, Machine Learning, Python, Data Science, "
    "or click one of the example questions above!"
)

# Friendly conversational responses for common greetings / farewells
GREETING_KEYWORDS = {"hi", "hello", "hey", "greetings", "good morning", "good afternoon", "good evening"}
THANKS_KEYWORDS = {"thanks", "thank you", "thank", "thx", "appreciate"}
BYE_KEYWORDS = {"bye", "goodbye", "see you", "exit", "quit"}


# ---------------------------------------------------------------------------
# NLTK Data Setup
# ---------------------------------------------------------------------------
def ensure_nltk_resources() -> bool:
    """Download required NLTK datasets if they are not already available."""
    resources = [
        ("tokenizers/punkt", "punkt"),
        ("tokenizers/punkt_tab", "punkt_tab"),
        ("corpora/stopwords", "stopwords"),
    ]
    all_ready = True
    for resource_path, package_name in resources:
        try:
            nltk.data.find(resource_path)
        except LookupError:
            try:
                nltk.download(package_name, quiet=True)
                nltk.data.find(resource_path)
            except Exception:
                all_ready = False
    return all_ready


NLTK_READY = ensure_nltk_resources()
if NLTK_READY:
    STOP_WORDS = set(stopwords.words("english"))
else:
    STOP_WORDS = set(ENGLISH_STOP_WORDS)

STEMMER = PorterStemmer()


# ---------------------------------------------------------------------------
# NLP Preprocessing
# ---------------------------------------------------------------------------
def preprocess_text(text: str) -> str:
    """
    Clean and normalize input text for TF-IDF vectorization:
    1. Convert text to lowercase and strip punctuation.
    2. Tokenize into individual words using NLTK.
    3. Remove English stop-words.
    4. Expand common AI/ML acronyms and apply Porter stemming.
    """
    if not text:
        return ""

    # Step 1: Lowercase and replace non-alphanumeric characters with spaces
    cleaned = re.sub(r"[^a-z0-9\s]", " ", text.lower())

    # Step 2: Tokenize with NLTK (with regex fallback if offline without NLTK data)
    if NLTK_READY:
        tokens = word_tokenize(cleaned)
    else:
        tokens = re.findall(r"\b\w+\b", cleaned)

    # Step 3: Remove stop-words while preserving meaningful tokens
    filtered_tokens = [token for token in tokens if token not in STOP_WORDS and token.strip()]

    # Fallback: if every word was a stop-word (e.g., "what is it"), keep original tokens
    if not filtered_tokens:
        filtered_tokens = tokens

    # Step 4: Apply Porter stemming to match singular/plural and verb forms
    return " ".join(STEMMER.stem(token) for token in filtered_tokens)


# ---------------------------------------------------------------------------
# FAQ Dataset Loading & TF-IDF Model Initialization
# ---------------------------------------------------------------------------
def load_faqs(filepath: str) -> list[dict[str, Any]]:
    """Load FAQ entries from the JSON dataset."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"FAQ dataset not found at: {filepath}")

    with open(filepath, "r", encoding="utf-8") as file:
        data = json.load(file)

    faqs = data.get("faqs", [])
    if not isinstance(faqs, list) or not faqs:
        raise ValueError("FAQ dataset must contain a non-empty 'faqs' list.")

    return faqs


faqs_data = load_faqs(FAQ_FILE_PATH)

# Preprocess every FAQ question so the TF-IDF model trains on normalized text
preprocessed_questions = [preprocess_text(item["question"]) for item in faqs_data]

# Initialize and fit the TF-IDF Vectorizer
# token_pattern keeps 1+ alphanumeric characters; sublinear_tf dampens repeated terms
vectorizer = TfidfVectorizer(token_pattern=r"(?u)\b\w+\b", ngram_range=(1, 2), sublinear_tf=True)
faq_tfidf_matrix = vectorizer.fit_transform(preprocessed_questions)


def get_chatbot_response(user_query: str) -> dict[str, Any]:
    """
    Find the best matching FAQ answer for a user query using TF-IDF
    and Cosine Similarity, or return a polite fallback response.
    """
    normalized_raw = re.sub(r"[^a-z0-9\s]", " ", user_query.lower()).strip()

    # Handle simple greetings / polite phrases cleanly
    if normalized_raw in GREETING_KEYWORDS:
        return {
            "reply": (
                "Hello! I'm your AI-Powered FAQ Assistant. Ask me anything about "
                "Artificial Intelligence, Machine Learning, Python, Data Science, or Technology!"
            ),
            "matched_question": None,
            "category": "Greeting",
            "confidence": 1.0,
            "found": True,
        }

    if normalized_raw in THANKS_KEYWORDS:
        return {
            "reply": "You're very welcome! Let me know if you have any more questions.",
            "matched_question": None,
            "category": "Conversation",
            "confidence": 1.0,
            "found": True,
        }

    if normalized_raw in BYE_KEYWORDS:
        return {
            "reply": "Goodbye! Feel free to come back anytime you have questions about AI or Python.",
            "matched_question": None,
            "category": "Conversation",
            "confidence": 1.0,
            "found": True,
        }

    # Preprocess the user's question
    processed_query = preprocess_text(user_query)
    if not processed_query:
        return {
            "reply": FALLBACK_MESSAGE,
            "matched_question": None,
            "category": None,
            "confidence": 0.0,
            "found": False,
        }

    # Transform query into TF-IDF vector and compute cosine similarity against all FAQs
    query_vector = vectorizer.transform([processed_query])
    similarities = cosine_similarity(query_vector, faq_tfidf_matrix).flatten()

    best_index = int(similarities.argmax())
    best_score = float(similarities[best_index])

    if best_score >= SIMILARITY_THRESHOLD:
        best_faq = faqs_data[best_index]
        return {
            "reply": best_faq["answer"],
            "matched_question": best_faq["question"],
            "category": best_faq.get("category", "General"),
            "confidence": round(best_score, 4),
            "found": True,
        }

    return {
        "reply": FALLBACK_MESSAGE,
        "matched_question": None,
        "category": None,
        "confidence": round(best_score, 4),
        "found": False,
    }


# ---------------------------------------------------------------------------
# Flask Application & Routes
# ---------------------------------------------------------------------------
app = Flask(__name__, static_folder=BASE_DIR, static_url_path="")
CORS(app)


@app.route("/", methods=["GET"])
def serve_index():
    """Serve the main chatbot HTML page."""
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/api/health", methods=["GET"])
def health_check():
    """Simple health check endpoint."""
    return jsonify({"status": "ok", "faq_count": len(faqs_data)}), 200


@app.route("/api/faqs", methods=["GET"])
def get_faqs():
    """Return all FAQ questions and categories for quick-example buttons."""
    questions = [
        {"id": item["id"], "category": item.get("category", "General"), "question": item["question"]}
        for item in faqs_data
    ]
    return jsonify({"faqs": questions, "total": len(questions)}), 200


@app.route("/api/chat", methods=["POST"])
def chat():
    """Receive a user question in JSON and return the closest FAQ answer."""
    if not request.is_json:
        return jsonify({"error": "Invalid request format. Please send JSON data."}), 400

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Malformed JSON payload."}), 400

    user_message = payload.get("message")
    if not isinstance(user_message, str) or not user_message.strip():
        return jsonify({"error": "Please enter a non-empty question."}), 400

    user_message = user_message.strip()
    if len(user_message) > 500:
        return jsonify({"error": "Question is too long. Please keep it under 500 characters."}), 400

    try:
        result = get_chatbot_response(user_message)
        return jsonify(result), 200
    except Exception as exc:
        app.logger.exception("Error processing chat message: %s", exc)
        return jsonify({"error": "An internal server error occurred while processing your question."}), 500


@app.errorhandler(404)
def not_found(_error):
    """Return JSON 404 for unknown API routes."""
    if request.path.startswith("/api/"):
        return jsonify({"error": "API endpoint not found."}), 404
    return jsonify({"error": "Resource not found."}), 404


@app.errorhandler(405)
def method_not_allowed(_error):
    """Return JSON 405 for unsupported HTTP methods."""
    return jsonify({"error": "HTTP method not allowed for this endpoint."}), 405


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"Loaded {len(faqs_data)} FAQs successfully.")
    print(f"Starting AI-Powered FAQ Chatbot at http://0.0.0.0:{port}")
    app.run(host="0.0.0.0", port=port, debug=False)
