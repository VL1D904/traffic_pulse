from repositories.base_repository import BaseRepository
from contracts.raw_track_contract import RawTrackContract
from dotenv import load_dotenv
from typing import List
import os


load_dotenv()


class FrameTracksRepository(BaseRepository):
    def __init__(self):
        super().__init__()
        self.channel = os.getenv("REDIS_FRAME_TRACKS_CHANNEL")
        self.frame_ttl = 60

    def delete_tracks_frame_history(self, video_id: int) -> None:
        tracks_key = f"video:{video_id}:tracks"
        self.client.delete(tracks_key)


    def add_track(self, track_data: RawTrackContract) -> None:
        meta_key = f"video:{track_data.video_id}:meta"
        tracks_key = f"video:{track_data.video_id}:tracks"

        pipe = self.client.pipeline()
        pipe.hset(meta_key, "frame_count", track_data.frame_count)
        pipe.rpush(tracks_key, track_data.model_dump_json())
        pipe.expire(meta_key, self.frame_ttl)
        pipe.expire(tracks_key, self.frame_ttl)
        pipe.execute()

    def check_is_new_frame(self, track_data: RawTrackContract) -> bool:
        meta_key = f"video:{track_data.video_id}:meta"
        frame_count = self.client.hget(meta_key, "frame_count")
        if frame_count is None:
            return False
        return int(frame_count) != track_data.frame_count

    def extract_all_tracks(self, video_id: int) -> List[RawTrackContract]:
        meta_key = f"video:{video_id}:meta"
        tracks_key = f"video:{video_id}:tracks"

        pipe = self.client.pipeline()
        pipe.hdel(meta_key, 'frame_count')
        pipe.lrange(tracks_key, 0, -1)
        _, raw_tracks = pipe.execute()
        tracks = [RawTrackContract.model_validate_json(track) for track in raw_tracks if track is not None]
        return tracks

        