from pydantic import BaseModel
from contracts.trajectory_points_contract import TrajectoryPointsContract
from typing import Optional, List


class TransformTrackContract(BaseModel):
    video_id: int
    session_id: str
    class_id: int
    track_id: int

    current_time: Optional[float] = None
    current_x_norm: Optional[float] = None
    current_y_norm: Optional[float] = None
    previous_x_norm: Optional[float] = None
    previous_y_norm: Optional[float] = None
    previous_time: Optional[float] = None

    current_speed_norm: Optional[float] = None
    max_speed_norm: Optional[float] = None
    min_speed_norm: Optional[float] = None
    avg_speed_norm: Optional[float] = None
    speed_variance: Optional[float] = None
    total_distance: Optional[float] = 0.0
    total_time: Optional[float] = None
    direction_rad: Optional[float] = None

    entry_x_norm: Optional[float] = None
    entry_y_norm: Optional[float] = None
    trajectory_points: List[TrajectoryPointsContract] = []

    detection_counts: int = 1
    missed_count: int = 0

