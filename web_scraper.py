from youtubesearchpython import VideosSearch
import requests
import urllib.parse
import re

def fetch_youtube_links(subject, level=None, limit=6):
    query = f"{subject} {level or 'tutorial'}"
    try:
        vs = VideosSearch(query, limit=limit)
        res = vs.result().get('result', [])
        links = [{'title': r.get('title'), 'link': r.get('link'), 'duration': r.get('duration')} for r in res]
        return links
    except Exception as e:
        print(f"[YouTube search failed for {query}] -> {e}")
        # fallback: return empty or pre-set links
        return [
            {'title': f'{subject} Full Course (YouTube)', 'link': 'https://www.youtube.com/results?search_query='+query, 'duration': 'N/A'}
        ]

def fetch_books(subject, limit=6):
    q = urllib.parse.quote(f"{subject} programming")
    url = f"https://www.googleapis.com/books/v1/volumes?q={q}&maxResults={limit}"
    try:
        r = requests.get(url, timeout=10)
        items = r.json().get('items', [])
        return [{'title': i['volumeInfo'].get('title'), 'preview': i['volumeInfo'].get('infoLink')} for i in items]
    except:
        return []

def fetch_quizzes(subject, limit=6):
    q = urllib.parse.quote(f"{subject} quiz")
    url = f"https://api.github.com/search/repositories?q={q}&sort=stars&order=desc"
    try:
        r = requests.get(url, timeout=10)
        items = r.json().get('items', [])[:limit]
        return [{'name': i['full_name'], 'url': i['html_url']} for i in items]
    except:
        return []