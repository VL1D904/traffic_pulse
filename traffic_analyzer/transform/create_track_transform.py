from transform.base_transform import BaseTransform
from contracts.transform_track_contract import TransformTrackContract
from contracts.raw_track_contract import RawTrackContract
from handlers.track_state_repository import TrackStateRepository
from typing import Optional


class CreateTrackTransform(BaseTransform):
    def __init__(self):
        self.track_state_repository: TrackStateRepository = TrackStateRepository()

    def create_track(self, raw_track_data: RawTrackContract) -> TransformTrackContract:
        track_key = f"track:{raw_track_data.track_id}:{raw_track_data.video_id}:{raw_track_data.session_id}"
        track_contract = self.track_state_repository.get_track_state(track_key)

        if track_contract is None:
            track_contract = TransformTrackContract(
                video_id=raw_track_data.video_id,
                session_id=raw_track_data.session_id,
                class_id=raw_track_data.track_type_id,
                track_id=raw_track_data.track_id,
            )

        return track_contract


    def transform(
            self, 
            raw_track_data: Optional[RawTrackContract] = None, 
            transform_context: Optional[TransformTrackContract] = None
        ) -> TransformTrackContract:
        return self.create_track(raw_track_data)