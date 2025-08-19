
import os
import json
from flask import Flask, render_template, request
import requests
from dotenv import load_dotenv

load_dotenv()
NEWSAPI_KEY = os.environ.get("NEWSAPI_KEY")

APP_DIR = os.path.dirname(os.path.abspath(__file__))
SAMPLE_PATH = os.path.join(APP_DIR, "data", "sample_headlines.json")

CATEGORIES = ["general","business","entertainment","health","science","sports","technology"]
COUNTRIES = ["us","gb","in","au","ca","de","fr","jp"]

def load_sample_data():
    with open(SAMPLE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def get_news(category=None, country="us", q=None, page_size=20):
    if not NEWSAPI_KEY:
        data = load_sample_data()
        return data.get("articles", [])

    if q:
        url = "https://newsapi.org/v2/everything"
        params = {"q": q, "pageSize": page_size, "sortBy": "publishedAt", "language": "en", "apiKey": NEWSAPI_KEY}
    else:
        url = "https://newsapi.org/v2/top-headlines"
        params = {"country": country, "category": category or "general", "pageSize": page_size, "apiKey": NEWSAPI_KEY}

    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    if data.get("status") != "ok":
        raise RuntimeError(data.get("message", "API error"))
    return data.get("articles", [])

app = Flask(__name__)

@app.route("/", methods=["GET"])
def index():
    q = (request.args.get("q") or "").strip()
    country = request.args.get("country") or "us"
    category = request.args.get("category") or "general"
    try:
        articles = get_news(category=category, country=country, q=q or None)
        error = None
    except Exception as e:
        articles = []
        error = str(e)
    return render_template("index.html", articles=articles, q=q, country=country, category=category, countries=COUNTRIES, categories=CATEGORIES, error=error)

if __name__ == "__main__":
    app.run(debug=True)
