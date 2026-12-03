from pydantic import BaseModel
from contracts.trajectory_points_contract import TrajectoryPointsContract
from typing import Optional, List


class TransformTrackContract(BaseModel):
    video_id: int
    session_id: str
    class_id: int
    track_id: int

    first_seen: Optional[float] = None
    last_seen: Optional[float] = None
    current_time: Optional[float] = None
    current_x_norm: Optional[float] = None
    current_y_norm: Optional[float] = None
    previous_x_norm: Optional[float] = None
    previous_y_norm: Optional[float] = None
    previous_time: Optional[float] = None

    current_speed_norm: float = 0.0
    max_speed_norm: float = 0.0
    min_speed_norm: Optional[float] = None
    avg_speed_norm: float = 0.0
    total_distance: float = 0.0
    total_time: float = 0.0
    direction_rad: Optional[float] = None
    sum_speed_norm: float = 0.0
    last_update_time: Optional[float] = None

    entry_x_norm: Optional[float] = None
    entry_y_norm: Optional[float] = None
    exit_x_norm: Optional[float] = None
    exit_y_norm: Optional[float] = None
    trajectory_points: List[TrajectoryPointsContract] = []

    detection_counts: int = 1
    missed_count: int = 0

