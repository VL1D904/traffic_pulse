from abc import ABC
from dotenv import load_dotenv
import redis
import os


load_dotenv()


class BaseRepository(ABC):
    def __init__(self):
        self.client: redis.Redis = redis.Redis(
            host=os.getenv("REDIS_HOST"),
            port=os.getenv("REDIS_PORT"),
            password=os.getenv("REDIS_PASSWORD"),
            decode_responses=True
        )