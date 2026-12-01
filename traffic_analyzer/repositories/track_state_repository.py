from dotenv import load_dotenv
from repositories.base_repository import BaseRepository
from contracts.transform_track_contract import TransformTrackContract
from contracts.raw_track_contract import RawTrackContract
import os


load_dotenv()


class TrackStateRepository(BaseRepository):
    def __init__(self):
        super().__init__()
        self.channel = os.getenv("REDIS_TRACK_STATE_CHANNEL")
        self.track_ttl = 60 * 30

    def get_track_key(self, raw_track_data: RawTrackContract) -> str:
        track_key = f"track:{raw_track_data.track_id}:{raw_track_data.video_id}:{raw_track_data.session_id}"
        return track_key

    def set_track_state(self, raw_track_data: RawTrackContract, track_contract: TransformTrackContract) -> None:
        track_key = self.get_track_key(raw_track_data)
        self.client.setex(
            name=track_key,
            time=self.track_ttl,
            value=track_contract.model_dump_json()
        )

    def get_track_state(self, raw_track_data: RawTrackContract) -> TransformTrackContract | None:
        track_key = self.get_track_key(raw_track_data)
        track_state = self.client.get(track_key)
        if track_state is None:
            return None
        track_contract = TransformTrackContract.model_validate_json(track_state)
        return track_contract

    def delete_track_state(self, raw_track_data: RawTrackContract) -> None:
        track_key = self.get_track_key(raw_track_data)
        self.client.delete(track_key)