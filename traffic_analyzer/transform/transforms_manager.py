from contracts.raw_track_contract import RawTrackContract
from contracts.transform_track_contract import TransformTrackContract
from transform.base_transform import BaseTransform
from typing import List, Optional


class TransformsManager:
    def __init__(
            self, 
            steps: List[BaseTransform],
            handler_track_health: BaseTransform
        ) -> None:
        self.steps: List[BaseTransform] = steps
        self.handler_track_health = handler_track_health
        self.transform_context: Optional[TransformTrackContract] = None

    def transform(self, raw_track_data: RawTrackContract) -> List[TransformTrackContract]:
        for step in self.steps:
            self.transform_context = step.transform(raw_track_data, self.transform_context)
        expired_tracks = self.handler_track_health.transform(raw_track_data)
        return expired_tracks    