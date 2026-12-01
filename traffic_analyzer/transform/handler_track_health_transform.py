from transform.base_transform import BaseTransform
from contracts.transform_track_contract import TransformTrackContract
from contracts.raw_track_contract import RawTrackContract
from repositories.frame_tracks_repository import FrameTracksRepository
from repositories.track_state_repository import TrackStateRepository
from typing import List



class HandlerTrackHealthTransform(BaseTransform):
    def __init__(self):
        self.frame_tracks_repository = FrameTracksRepository()
        self.track_state_repository = TrackStateRepository()
        

    def handle_tracks_health(self, video_id: int) -> List[TransformTrackContract]:
        all_active_tracks = self.frame_tracks_repository.extract_all_tracks(video_id)
        active_tracks_id = {track.track_id for track in all_active_tracks}
        all_tracks = self.track_state_repository.get_all_tracks_video(video_id)

        expired_tracks = []

        for track in all_tracks:
            if track.track_id in active_tracks_id:
                continue
            track.missed_count += 1
            if track.missed_count >= 10:
                expired_tracks.append(track)
                self.track_state_repository.delete_track_state(track)
            else:
                self.track_state_repository.set_track_state(track)

        return expired_tracks

    def transform(
            self, 
            raw_track_data: RawTrackContract, 
            transform_context: TransformTrackContract = None
        ) -> List[TransformTrackContract]:
        expired_tracks: List[TransformTrackContract] = []
        is_new_frame = self.frame_tracks_repository.check_is_new_frame(raw_track_data)
        if is_new_frame:
            expired_tracks = self.handle_tracks_health(raw_track_data.video_id)
            self.frame_tracks_repository.delete_tracks_frame_history(raw_track_data.video_id)
        self.frame_tracks_repository.add_track(raw_track_data)
        return expired_tracks