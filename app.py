from fastapi import FastAPI
from redis import Redis, exceptions
import time

# Initialize FastAPI app
app = FastAPI(title="User API Service")

# Connect to the Redis service defined in docker-compose.yml
# The hostname 'cache' resolves to the Redis container name
# It will keep retrying until Redis is ready (for robustness)
redis_client = None
MAX_RETRIES = 5
RETRY_DELAY = 3

for i in range(MAX_RETRIES):
    try:
        # Port 6379 is the default for Redis
        redis_client = Redis(host='cache', port=6379, decode_responses=True)
        redis_client.ping()
        print("Successfully connected to Redis.")
        break
    except exceptions.ConnectionError:
        print(f"Waiting for Redis... Retrying in {RETRY_DELAY} seconds. ({i+1}/{MAX_RETRIES})")
        time.sleep(RETRY_DELAY)
else:
    print("Could not connect to Redis. Starting without cache access.")
    redis_client = None

@app.get("/")
def read_root():
    return {"status": "User API running", "email_prefix": "23f3004443"}

@app.get("/health")
def check_health():
    """Checks the health of both the API and the Redis connection."""
    api_status = "ok"
    redis_status = "unavailable"
    
    if redis_client:
        try:
            redis_client.ping()
            redis_status = "ok"
            # Demonstrate communication by setting and getting a key
            redis_client.set("status_key", "healthy")
            test_value = redis_client.get("status_key")
        except exceptions.ConnectionError:
            redis_status = "connection error"
    
    return {
        "api_status": api_status,
        "redis_status": redis_status,
        "communication_test": redis_status == "ok",
        "email_prefix": "23f3004443"
    }
