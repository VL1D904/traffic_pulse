from dotenv import load_dotenv
from repositories.base_repository import BaseRepository
from contracts.transform_track_contract import TransformTrackContract
from contracts.raw_track_contract import RawTrackContract
from typing import List
import os


load_dotenv()


class TrackStateRepository(BaseRepository):
    def __init__(self):
        super().__init__()
        self.channel = os.getenv("REDIS_TRACK_STATE_CHANNEL")
        self.track_ttl = 60 * 30

    def get_track_key(self, track_data: RawTrackContract | TransformTrackContract) -> str:
        track_key = f"track:{track_data.track_id}:{track_data.video_id}"
        return track_key

    def get_track_key_pattern(self, video_id: int) -> str:
        track_key = f"track:*:{video_id}"
        return track_key

    def set_track_state(self, track_contract: TransformTrackContract) -> None:
        track_key = self.get_track_key(track_contract)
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

    def get_all_tracks_video(self, video_id: int) -> List[TransformTrackContract]:
        key_pattern = self.get_track_key_pattern(video_id)
        keys = list(self.client.scan_iter(key_pattern))

        if not keys:
            return []
        raw_tracks = self.client.mget(keys)
        tracks = [
            TransformTrackContract.model_validate_json(track)
            for track in raw_tracks
            if track is not None
        ]
        return tracks


    def delete_track_state(self, track_data: TransformTrackContract) -> None:
        track_key = self.get_track_key(track_data)
        self.client.delete(track_key)