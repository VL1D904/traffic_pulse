from pydantic import BaseModel


class TrajectoryPointsContract(BaseModel):
    x_norm: float
    y_norm: float
    speed: float
    time: float