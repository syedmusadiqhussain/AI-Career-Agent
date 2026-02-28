import os
import httpx
from dotenv import load_dotenv

load_dotenv()

def test_jsearch():
    key = os.getenv("JSEARCH_API_KEY")
    host = os.getenv("JSEARCH_API_HOST", "jsearch.p.rapidapi.com")
    print(f"Testing JSearch with key: {key[:5]}...")
    
    headers = {
        "x-rapidapi-key": key,
        "x-rapidapi-host": host,
    }
    
    try:
        with httpx.Client(timeout=10) as client:
            response = client.get(
                "https://jsearch.p.rapidapi.com/search",
                headers=headers,
                params={"query": "Python", "num_pages": 1}
            )
            print(f"JSearch Status: {response.status_code}")
            if response.status_code == 200:
                print("JSearch: SUCCESS")
            else:
                print(f"JSearch: FAILED - {response.text}")
    except Exception as e:
        print(f"JSearch Exception: {e}")

def test_apollo():
    key = os.getenv("APOLLO_API_KEY")
    print(f"Testing Apollo with key: {key[:5]}...")
    
    headers = {
        "Content-Type": "application/json",
        "Cache-Control": "no-cache",
        "X-Api-Key": key,
    }
    
    body = {
        "domains": ["google.com"],
        "per_page": 1,
    }
    
    try:
        with httpx.Client(timeout=10) as client:
            response = client.post(
                "https://api.apollo.io/api/v1/mixed_people/api_search",
                headers=headers,
                json=body
            )
            print(f"Apollo Status: {response.status_code}")
            if response.status_code == 200:
                print("Apollo: SUCCESS")
            else:
                print(f"Apollo: FAILED - {response.text}")
    except Exception as e:
        print(f"Apollo Exception: {e}")

if __name__ == "__main__":
    test_jsearch()
    print("-" * 20)
    test_apollo()
