import requests
import os
import json
import time
import jwt 
from dotenv import load_dotenv


load_dotenv()

BASE_URL = "https://hub.docker.com/"
CACHE_FILE = ".jwt_cache"
HEADERS = {
        "Content-type": "application/json"
        }

def write_cache(token_info):
    with open(CACHE_FILE, 'w') as f:
        json.dump(token_info, f)

def check_JWT():
    if not os.path.exists(CACHE_FILE):
        return None

    try:
        with open(CACHE_FILE, 'r') as f:
            token_info = json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return None

    if time.time() < token_info.get('expires_at', 0):
        print("Using cached JWT.")
        return token_info['access_token']
    else:
        print("Cached JWT has expired.")
        return None


def get_JWT():
    login_url = f"{BASE_URL}/v2/auth/token"

    payload = {

            "identifier": os.getenv('USERNAME'),
            "secret": os.getenv('DOCKER_PAT'),
    }

    response = requests.post(login_url, json=payload)
    if response.status_code == 200:
        data = response.json()
        access_token = data['access_token'] 

        try:
            decoded_token = jwt.decode(access_token, options={"verify_signature": False})
            expires_at = decoded_token.get('exp')
            if expires_at is None:
                expires_at = time.time() + data.get('expires_in', 3600)
                print("Warning: 'exp' claim not found in JWT, falling back to 'expires_in'.")

        except jwt.exceptions.DecodeError:
            print("Error decoding JWT, falling back to 'expires_in'.")
            expires_at = time.time() + data.get('expires_in', 3600) 

        token_info = {
            'access_token': access_token,
            'expires_at': expires_at
        }
        write_cache(token_info)
        return token_info['access_token']
    else:
        print(f"Error getting JWT: {response.text}")
        return None


