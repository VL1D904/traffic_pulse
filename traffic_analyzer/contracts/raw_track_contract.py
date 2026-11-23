from pydantic import BaseModel, field_validator


class RawTrackContract(BaseModel):
    video_id: int
    session_id: str
    track_id: int
    track_type_id: int
    detection_time: float
    bbox_x1_px: int
    bbox_y1_px: int
    bbox_x2_px: int
    bbox_y2_px: int
    frame_count: int
    confidence: float
    frame_width: int
    frame_height: int

    @field_validator('confidence')
    @classmethod
    def validate(cls, value):
        if not 0 <= value <= 1:
            raise ValueError("confidence должно быть между 0 и 1")
        return value