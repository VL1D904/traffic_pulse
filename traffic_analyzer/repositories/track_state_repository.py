from dotenv import load_dotenv
from repositories.base_repository import BaseRepository
from contracts.transform_track_contract import TransformTrackContract
import os


load_dotenv()


class TrackStateRepository(BaseRepository):
    def __init__(self):
        super().__init__()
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