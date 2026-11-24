from transform.base_transform import BaseTransform
from contracts.raw_track_contract import RawTrackContract
from contracts.transform_track_contract import TransformTrackContract
from contracts.trajectory_points_contract import TrajectoryPointsContract
from typing import Optional


class CalculateMetricsTransform(BaseTransform):
    def update_frame_counts(self, context: TransformTrackContract) -> TransformTrackContract:
        context.detection_counts += 1
        context.missed_count = 0
        return context

    def calc_norm_coords(
            self, 
            context: TransformTrackContract, 
            raw: RawTrackContract
        ) -> TransformTrackContract:
        current_x_norm = ((raw.bbox_x2_px + raw.bbox_x1_px) / 2) / raw.frame_width
        current_y_norm = raw.bbox_y2_px / raw.frame_height

        if context.entry_x_norm is None and context.entry_y_norm is None:
            context.entry_x_norm = current_x_norm
            context.entry_y_norm = current_y_norm

        context.previous_x_norm = context.current_x_norm
        context.previous_y_norm = context.current_y_norm
        context.current_x_norm = current_x_norm
        context.current_y_norm = current_y_norm
        return context

    def update_time(self, context: TransformTrackContract, raw: RawTrackContract) -> TransformTrackContract:
        context.previous_time = context.current_time
        context.current_time = raw.detection_time
        return context

    def calc_norm_speed(self, context: TransformTrackContract) -> TransformTrackContract:
        if not all([context.previous_time, context.previous_x_norm, context.previous_y_norm]):
            return context

        distance = (
            (context.current_x_norm - context.previous_x_norm) ** 2
            +
            (context.current_y_norm - context.previous_y_norm) ** 2
        ) ** 0.5
        delta_time = context.current_time - context.previous_time
        current_speed_norm = distance / delta_time if delta_time != 0 else 0.0
        context.current_speed_norm = current_speed_norm
        # context.total_distance += distance
        return context

    def calc_trajectory_point(self, context: TransformTrackContract) -> TransformTrackContract:
        if not all([context.current_x_norm, context.current_y_norm, context.current_speed_norm, context.current_time]):
            return context
        
        trajectory_point = TrajectoryPointsContract(
            x_norm=context.current_x_norm,
            y_norm=context.current_y_norm,
            speed=context.current_speed_norm,
            time=context.current_time
        )
        context.trajectory_points.append(trajectory_point)
        return context


    def transform(self, raw_track_data: RawTrackContract, transform_context: TransformTrackContract) -> TransformTrackContract:
        print(transform_context)
        transform_context = self.update_frame_counts(transform_context)
        transform_context = self.calc_norm_coords(transform_context, raw_track_data)
        transform_context = self.update_time(transform_context, raw_track_data)
        transform_context = self.calc_norm_speed(transform_context)
        transform_context = self.calc_trajectory_point(transform_context)
        return transform_context