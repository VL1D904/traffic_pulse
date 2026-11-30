from transform.base_transform import BaseTransform
from repositories.track_state_repository import TrackStateRepository
from contracts.raw_track_contract import RawTrackContract
from contracts.transform_track_contract import TransformTrackContract


class SaveTrackStateTransform(BaseTransform):
    def __init__(self):
        self.track_state_repository: TrackStateRepository = TrackStateRepository()

    def transform(self, raw_track_data: RawTrackContract, transform_context: TransformTrackContract) -> TransformTrackContract:
        track_key = f"track:{transform_context.track_id}:{transform_context.video_id}:{transform_context.session_id}"
        self.track_state_repository.set_track_state(track_key, transform_context)
        return transform_context