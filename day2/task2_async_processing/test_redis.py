
import os
import redis
from pathlib import Path
from dotenv import load_dotenv

# Load .env from the Day 2 root folder
env_path = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(env_path)

url = os.getenv("REDIS_URL")

if not url:
    print("ERROR: REDIS_URL not found in .env")
    exit()

try:
    client = redis.from_url(url)
    print("Connecting to Upstash Redis...")
    print("Redis connection:", client.ping())
    print("Redis is ready!")

except Exception as e:
    print("Redis connection failed:", e)
