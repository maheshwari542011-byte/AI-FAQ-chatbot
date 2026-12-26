# AI-Powered FAQ Chatbot

An intelligent, full-stack FAQ Chatbot built with **Python Flask**, **NLTK**, **Scikit-learn (TF-IDF + Cosine Similarity)**, and a modern **HTML/CSS/JavaScript** interface.

Instead of relying on rigid keyword rules, the chatbot understands user questions by converting text into numerical TF-IDF vectors and finding the closest FAQ match using Cosine Similarity.

---

## Key Features

- **Natural Language Processing (NLTK):** Lowercasing, punctuation cleanup, tokenization, and English stop-word removal.
- **Machine Learning Matching:** Uses `TfidfVectorizer` and `cosine_similarity` from Scikit-learn to score user queries against **37 curated FAQs** (AI, Machine Learning, Python, Data Science, and Technology).
- **Similarity Threshold & Fallback:** Applies a confidence threshold (`0.22`) so unrelated questions receive a polite fallback message instead of wrong answers.
- **Modern Chat UI:** Blue-and-purple gradient theme, left/right chat alignment, timestamps, typing indicator animation, clickable example questions, **Clear Chat** button, and mobile-responsive layout.
- **REST API Backend:** Clean Flask endpoints (`/api/chat`, `/api/faqs`, `/api/health`) with JSON responses and error handling.

---

## Project Structure

```text
Ai1/
├── app.py              # Flask server, NLTK preprocessing & TF-IDF cosine similarity engine
├── faq_data.json       # JSON dataset containing 37 AI/ML/Python/Tech FAQs
├── index.html          # Main chatbot web interface
├── style.css           # Blue & purple responsive UI styling
├── script.js           # Frontend chat logic, typing indicator & API calls
├── requirements.txt    # Python package dependencies
└── README.md           # Project documentation and setup guide
```

---

## How It Works (Beginner-Friendly Overview)

1. **User asks a question** in the browser (`index.html` + `script.js`).
2. **JavaScript sends a POST request** to the Flask backend at `/api/chat` with JSON data `{"message": "..."}`.
3. **NLTK preprocesses the text** in `app.py`:
   - Converts everything to lowercase (`"What is AI?"` -> `"what is ai"`).
   - Splits the sentence into word tokens (`["what", "is", "ai"]`).
   - Removes common filler words like `"what"` and `"is"` (`["ai"]`).
4. **TF-IDF converts words into numbers** so important topic words get higher weights.
5. **Cosine Similarity compares** the user's vector against all FAQ vectors and picks the highest score.
6. **If the score is `>= 0.22`**, Flask returns the matching FAQ answer in JSON. Otherwise, it returns a friendly fallback message.

---

## How to Run in VS Code

1. **Open the project folder** (`Ai1`) in VS Code.
2. **Open the VS Code Terminal** (`Ctrl + ~` or **Terminal -> New Terminal**).
3. *(Optional)* Create and activate a virtual environment:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
4. **Install the required packages:**
   ```powershell
   pip install -r requirements.txt
   ```
5. **Start the Flask server:**
   ```powershell
   python app.py
   ```
6. **Open your browser** and go to:
   ```text
   http://127.0.0.1:5000
   ```

> **Note:** On the very first run, `app.py` automatically checks for and downloads the required NLTK data (`punkt`, `punkt_tab`, `stopwords`).

---

## API Endpoints

| Method | Endpoint      | Description                              |
| ------ | ------------- | ---------------------------------------- |
| `GET`  | `/`           | Serves the chatbot web interface         |
| `GET`  | `/api/health` | Returns server status and FAQ count      |
| `GET`  | `/api/faqs`   | Lists all FAQ questions and categories   |
| `POST` | `/api/chat`   | Accepts `{"message": "..."}` and returns JSON answer |

---

## Deploying to Render

1. Push the project files (`app.py`, `faq_data.json`, `index.html`, `style.css`, `script.js`, `requirements.txt`) to a GitHub repository.
2. Create a new **Web Service** on [Render](https://render.com/) connected to your repository.
3. Configure the service settings:
   - **Environment:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
4. Deploy — Render automatically provides the `PORT` environment variable and runs `gunicorn app:app` on Linux. (Note: `gunicorn` requires a Unix/Linux environment and does not run directly on Windows due to Python's `fcntl` module; locally on Windows, run `python app.py`.)
