from pydantic import BaseModel
from contracts.trajectory_points_contract import TrajectoryPointsContract
from typing import Optional, List


class TransformTrackContract(BaseModel):
    video_id: int
    session_id: str
    class_id: int
    track_id: int

    current_time: Optional[float]
    current_x_norm: Optional[float]
    current_y_norm: Optional[float]
    previous_x_norm: Optional[float]
    previous_y_norm: Optional[float]
    previous_time: Optional[float]

    current_speed_norm: Optional[float]
    max_speed_norm: Optional[float]
    min_speed_norm: Optional[float]
    avg_speed_norm: Optional[float]
    speed_variance: Optional[float]
    total_distance: Optional[float]
    total_time: Optional[float]
    direction_rad: Optional[float]

    entry_x_norm: Optional[float]
    entry_y_norm: Optional[float]
    trajectory_points: Optional[List[TrajectoryPointsContract]]

    detection_counts: int
    missed_count: int

