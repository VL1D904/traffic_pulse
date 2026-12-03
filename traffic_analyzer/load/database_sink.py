from contracts.transform_track_contract import TransformTrackContract
from dotenv import load_dotenv
from typing import Optional, List
from datetime import datetime, timezone
import uuid
import asyncpg
import os
import json


load_dotenv()


class DatabaseSink():
    def __init__(self) -> None:
        self.connection: Optional[asyncpg.Connection] = None
        
    async def connect(self):
        self.connection = await asyncpg.connect(
            database=os.getenv("DATABASE_NAME"),
            user=os.getenv("DATABASE_USER"),
            password=os.getenv("DATABASE_PASSWORD"),
            host=os.getenv("DATABASE_HOST"),
            port=os.getenv("DATABASE_PORT"),
        )

    async def close(self):
        await self.connection.close()

    @staticmethod
    def to_naive_utc(ts: Optional[float]) -> datetime:
        if ts is None:
            return datetime.now(timezone.utc).replace(tzinfo=None)

        if ts > 1e11:
            ts = ts / 1000.0

        return datetime.fromtimestamp(ts, tz=timezone.utc).replace(tzinfo=None)

    async def insert_tracks(self, tracks: List[TransformTrackContract]) -> None:
        if not tracks:
            return

        if not self.connection:
            raise RuntimeError("Отсутсвует подключение к БД")

        query = """
            insert into core.tracks (
                track_id, class_id, video_id, session_id,
                first_seen, last_seen, duration_seconds, detection_count,
                entry_x_norm, entry_y_norm, exit_x_norm, exit_y_norm,
                trajectory_length_norm, direction_rad,
                avg_speed_norm, max_speed_norm, min_speed_norm, sum_speed_norm
            ) values (
                $1, $2, $3, $4,
                $5, $6, $7, $8,
                $9, $10, $11, $12,
                $13, $14,
                $15, $16, $17, $18
            )
            on conflict (video_id, session_id, track_id, first_seen) do update set
                class_id = excluded.class_id,
                last_seen = excluded.last_seen,
                duration_seconds = excluded.duration_seconds,
                detection_count = excluded.detection_count,
                entry_x_norm = excluded.entry_x_norm,
                entry_y_norm = excluded.entry_y_norm,
                exit_x_norm = excluded.exit_x_norm,
                exit_y_norm = excluded.exit_y_norm,
                trajectory_length_norm = excluded.trajectory_length_norm,
                direction_rad = excluded.direction_rad,
                avg_speed_norm = excluded.avg_speed_norm,
                max_speed_norm = excluded.max_speed_norm,
                min_speed_norm = excluded.min_speed_norm,
                sum_speed_norm = excluded.sum_speed_norm
        """

        records = [
            (
                t.track_id,
                t.class_id,
                t.video_id,
                uuid.UUID(t.session_id),
                self.to_naive_utc(t.first_seen),
                self.to_naive_utc(t.last_seen),
                t.total_time / 1000,
                t.detection_counts,
                t.entry_x_norm if t.entry_x_norm is not None else 0.0,
                t.entry_y_norm if t.entry_y_norm is not None else 0.0,
                t.exit_x_norm if t.exit_x_norm is not None else 0.0,
                t.exit_y_norm if t.exit_y_norm is not None else 0.0,
                t.total_distance,
                t.direction_rad,
                t.avg_speed_norm,
                t.max_speed_norm,
                t.min_speed_norm if t.min_speed_norm is not None else 0.0,
                t.sum_speed_norm
            )
            for t in tracks
        ]

        async with self.connection.transaction():
            await self.connection.executemany(query, records)

    async def insert_tracks_history(self, tracks: List[TransformTrackContract]) -> None:
        if not tracks:
            return

        if not self.connection:
            raise RuntimeError("Отсутсвует подключение к БД")

        query = """
            insert into core.tracks_trajectory_history (
                track_id, session_id, video_id, first_seen,
                trajectory_points, point_count
            )
            values (
                $1, $2, $3, $4,
                $5, $6
            )
            on conflict (session_id, track_id, first_seen) do update set
                video_id = excluded.video_id,
                trajectory_points = excluded.trajectory_points,
                point_count = excluded.point_count
        """

        records = [
            (
                t.track_id,
                uuid.UUID(t.session_id),
                t.video_id,
                self.to_naive_utc(t.first_seen),
                json.dumps([p.model_dump(mode='json') for p in t.trajectory_points]),
                len(t.trajectory_points)
            )
            for t in tracks
        ]

        async with self.connection.transaction():
            await self.connection.executemany(query, records)

    async def load(self, tracks: List[TransformTrackContract]) -> None:
        await self.insert_tracks(tracks)
        await self.insert_tracks_history(tracks)