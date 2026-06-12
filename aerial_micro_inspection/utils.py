
import yaml
import os
import numpy as np

def load_yaml(path):
    if not path or not os.path.exists(path):
        return None
    with open(path, 'r') as f:
        return yaml.safe_load(f)


def quaternion_to_rotmat(q):
    x, y, z, w = q.x, q.y, q.z, q.w
    return np.array([
        [1-2*(y*y+z*z),   2*(x*y - z*w), 2*(x*z + y*w)],
        [2*(x*y + z*w), 1-2*(x*x+z*z),   2*(y*z - x*w)],
        [2*(x*z - y*w),   2*(y*z + x*w), 1-2*(x*x+y*y)]
    ])


def is_inspection_only_mode(config):
    pipeline_cfg = config.get('pipeline', {}) if config else {}
    return pipeline_cfg.get('camera_mode') == 'inspection_only'


def resolve_surface_camera_topic(config):
    """ROS image topic for surface / tree detection."""
    input_cfg = config.get('input', {})
    if is_inspection_only_mode(config):
        return input_cfg.get(
            'inspection_topic',
            input_cfg.get('ai_image_topic', '/inspection_cam/rgb_image/image_raw'),
        )
    return input_cfg.get('nav_rgb_topic', input_cfg.get('nav_image_topic'))