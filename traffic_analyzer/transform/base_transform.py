from abc import ABC, abstractmethod
from contracts.raw_track_contract import RawTrackContract
from contracts.transform_track_contract import TransformTrackContract
from typing import Optional, List, Union


class BaseTransform(ABC):
    @abstractmethod
    def transform(
        self, 
        raw_track_data: Optional[RawTrackContract] = None, 
        transform_context: Optional[TransformTrackContract] = None
    ) -> Union[TransformTrackContract| List[TransformTrackContract]]:
        pass