from contracts.transform_track_contract import TransformTrackContract
from contracts.raw_track_contract import RawTrackContract
from repositories.track_state_repository import TrackStateRepository
from typing import List
import time



class HandlerTrackLoad():
    def __init__(self):
        self.track_state_repository = TrackStateRepository()
        self.track_ttl = 1000 * 60 * 5

    def load_tracks(self) -> List[TransformTrackContract]:
        tracks = self.track_state_repository.get_all_tracks()
        for track in tracks:
            if track.last_update_time < time.time_ns() - self.track_ttl:
                self.track_state_repository.delete_track_state(track)
            return tracks