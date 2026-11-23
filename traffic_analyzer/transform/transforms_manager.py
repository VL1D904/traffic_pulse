from contracts.raw_track_contract import RawTrackContract
from contracts.transform_track_contract import TransformTrackContract
from transform.base_transform import BaseTransform
from typing import List, Optional


class TransformsManager:
    def __init__(
            self, 
            create_track: BaseTransform, 
            steps: List[BaseTransform], 
            check_alive_tracks: BaseTransform
        ) -> None:
        self.create_track: BaseTransform = create_track
        self.steps: List[BaseTransform] = steps
        self.check_alive_tracks: BaseTransform = check_alive_tracks
        self.transform_context: Optional[TransformTrackContract] = None

    def transform(self, raw_track_data: RawTrackContract) -> List[TransformTrackContract]:
        self.transform_context = self.create_track.transform(raw_track_data)
        for step in self.steps:
            self.transform_context = step.transform(raw_track_data, self.transform_context)
        not_alive_tracks = self.check_alive_tracks.transform()
        return not_alive_tracks