import os

BASE_URL = os.getenv("PIZZA_API_URL", "http://localhost:8080").rstrip("/")
TIMEOUT = 5
