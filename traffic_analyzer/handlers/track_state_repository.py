from dotenv import load_dotenv
from contracts.transform_track_contract import TransformTrackContract
import redis
import os


load_dotenv()


class TrackStateRepository:
    def __init__(self):
        self.client = redis.Redis(
            host=os.getenv("REDIS_HOST"),
            port=os.getenv("REDIS_PORT"),
            password=os.getenv("REDIS_PASSWORD"),
            decode_responses=True
        )
        self.channel = os.getenv("REDIS_TRACK_STATE_CHANNEL")
        self.track_ttl = 60 * 30

    def set_track_state(self, track_key: str, track_contract: TransformTrackContract) -> None:
        self.client.setex(
            name=track_key,
            time=self.track_ttl,
            value=track_contract.model_dump_json()
        )

    def get_track_state(self, track_key: str) -> TransformTrackContract | None:
        track_state = self.client.get(track_key)
        if track_state is None:
            return None
        track_contract = TransformTrackContract.model_validate_json(track_state)
        return track_contract