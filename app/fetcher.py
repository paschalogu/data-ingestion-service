import os
import requests
from tenacity import retry, stop_after_attempt, wait_exponential

API_URL = os.getenv("API_URL")

@retry(stop=stop_after_attempt(5), wait=wait_exponential(min=1, max=10))
def fetch_users():
    response = requests.get(API_URL, timeout=5)
    response.raise_for_status()

    data = response.json()
    if not isinstance(data, list):
        raise ValueError("Invalid API response format")

    return data