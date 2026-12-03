from transform.base_transform import BaseTransform
from contracts.raw_track_contract import RawTrackContract
from contracts.transform_track_contract import TransformTrackContract
from contracts.trajectory_points_contract import TrajectoryPointsContract
import math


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
        context.exit_x_norm = context.current_x_norm
        context.exit_y_norm = context.current_y_norm
        return context

    def update_time(self, context: TransformTrackContract, raw: RawTrackContract) -> TransformTrackContract:
        if context.first_seen is None:
            context.first_seen = raw.detection_time
        context.previous_time = context.current_time
        context.current_time = raw.detection_time
        context.last_seen = context.current_time
        context.last_update_time = context.current_time
        return context

    def calc_norm_speed(self, context: TransformTrackContract) -> TransformTrackContract:
        if context.previous_time is None or \
            context.previous_x_norm is None or \
            context.previous_y_norm is None:
            return context

        distance = (
            (context.current_x_norm - context.previous_x_norm) ** 2
            +
            (context.current_y_norm - context.previous_y_norm) ** 2
        ) ** 0.5
        delta_time = context.current_time - context.previous_time
        current_speed_norm = distance / delta_time if delta_time != 0 else 0.0
        context.current_speed_norm = current_speed_norm
        context.sum_speed_norm += context.current_speed_norm
        context.total_distance += distance
        return context

    def calc_trajectory_point(self, context: TransformTrackContract) -> TransformTrackContract:
        if context.current_x_norm is None or\
            context.current_y_norm is None or\
            context.current_speed_norm is None or\
            context.current_time is None:
            return context
        
        trajectory_point = TrajectoryPointsContract(
            x_norm=context.current_x_norm,
            y_norm=context.current_y_norm,
            speed=context.current_speed_norm,
            time=context.current_time
        )
        context.trajectory_points.append(trajectory_point)
        return context

    def update_max_speed(self, transform_context: TransformTrackContract) -> TransformTrackContract:
        if transform_context.current_speed_norm is not None and \
            transform_context.current_speed_norm > transform_context.max_speed_norm:
            transform_context.max_speed_norm = transform_context.current_speed_norm
        return transform_context

    def update_min_speed(self, transform_context: TransformTrackContract) -> TransformTrackContract:
            if transform_context.current_speed_norm is not None and \
                (
                    transform_context.min_speed_norm is None or\
                    transform_context.current_speed_norm < transform_context.min_speed_norm
                ):
                transform_context.min_speed_norm = transform_context.current_speed_norm
            return transform_context

    def update_avg_speed(self, transform_context: TransformTrackContract) -> TransformTrackContract:
        speed_count = transform_context.detection_counts - 1
        if transform_context.current_speed_norm is not None:
            new_avg = (
                transform_context.avg_speed_norm * (speed_count - 1)
                + transform_context.current_speed_norm
            ) / transform_context.detection_counts
            transform_context.avg_speed_norm = new_avg
        return transform_context

    def update_total_time(self, transform_context: TransformTrackContract) -> TransformTrackContract:
        if transform_context.current_time is not None and transform_context.previous_time is not None:
            transform_context.total_time += transform_context.current_time - transform_context.previous_time
        return transform_context

    def calc_direction_rad(self, transform_context: TransformTrackContract) -> TransformTrackContract:
        if (
            transform_context.previous_x_norm is None
            or transform_context.previous_y_norm is None
            or transform_context.current_y_norm is None
            or transform_context.current_x_norm is None
        ):
            return transform_context

        dx = transform_context.current_x_norm - transform_context.previous_x_norm
        dy = transform_context.current_y_norm - transform_context.previous_y_norm

        if dx == 0.0 and dy == 0.0:
            return transform_context

        transform_context.direction_rad = math.atan2(dy, dx)
        return transform_context

    def transform(self, raw_track_data: RawTrackContract, transform_context: TransformTrackContract) -> TransformTrackContract:
        transform_context = self.update_frame_counts(transform_context)
        transform_context = self.calc_norm_coords(transform_context, raw_track_data)
        transform_context = self.update_time(transform_context, raw_track_data)
        transform_context = self.calc_norm_speed(transform_context)
        transform_context = self.calc_trajectory_point(transform_context)
        transform_context = self.update_max_speed(transform_context)
        transform_context = self.update_min_speed(transform_context)
        transform_context = self.update_total_time(transform_context)
        transform_context = self.update_avg_speed(transform_context)
        transform_context = self.calc_direction_rad(transform_context)
        return transform_context