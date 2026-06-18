#!/usr/bin/env python3
import math
import yaml

import cv2
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge


class CameraZoomTransformer(Node):
    def __init__(self):
        super().__init__('camera_zoom_transformer')

        self.bridge = CvBridge()

        # --- load params / mission config ---
        self.declare_parameter('mission_config_file', '')
        mission_config_file = self.get_parameter('mission_config_file').value
        mission_config = {}
        if mission_config_file:
            with open(mission_config_file, 'r') as f:
                mission_config = yaml.safe_load(f) or {}

        input_cfg = mission_config.get('input', {})
        zoom_cfg = mission_config.get('zoom_transformation', {})

        self.declare_parameter('wide_view_value', float(zoom_cfg.get('wide_view_value', 1.5708)))
        self.declare_parameter('zoom_view_value', float(zoom_cfg.get('zoom_view_value', 0.16057)))
        self.declare_parameter(
            'input_topic',
            str(input_cfg.get(
                'nav_rgb_raw_topic',
                input_cfg.get('nav_rgb_topic', input_cfg.get('nav_image_topic', '/nav_cam/rgb_image/image_raw'))
            )),
        )
        self.declare_parameter('wide_output_topic', '/camera/wide/image_raw')
        self.declare_parameter('zoom_output_topic', '/camera/zoom/image_raw')

        self.wide_fov = float(self.get_parameter('wide_view_value').value)
        self.zoom_fov = float(self.get_parameter('zoom_view_value').value)
        self.input_topic = str(self.get_parameter('input_topic').value)
        self.wide_output_topic = str(self.get_parameter('wide_output_topic').value)
        self.zoom_output_topic = str(self.get_parameter('zoom_output_topic').value)

        self.crop_ratio = math.tan(self.zoom_fov / 2.0) / math.tan(self.wide_fov / 2.0)

        # --- ROS pubs/subs ---
        qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,
        )
        self.subscription = self.create_subscription(Image, self.input_topic, self.image_callback, qos)
        self.wide_pub = self.create_publisher(Image, self.wide_output_topic, 10)
        self.zoom_pub = self.create_publisher(Image, self.zoom_output_topic, 10)

        self.get_logger().info('Zoom transformer ready')
        self.get_logger().info(f'input={self.input_topic} wide_out={self.wide_output_topic} zoom_out={self.zoom_output_topic}')
        self.get_logger().info(f'wide_fov={self.wide_fov:.5f} zoom_fov={self.zoom_fov:.5f} crop_ratio={self.crop_ratio:.5f}')

    def image_callback(self, msg: Image):
        try:
            cv_img = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as exc:
            self.get_logger().error(f'CV Bridge error: {exc}')
            return

        h, w = cv_img.shape[:2]
        if w <= 0 or h <= 0:
            return

        crop_w = int(round(w * self.crop_ratio))
        crop_h = int(round(h * self.crop_ratio))
        crop_w = max(1, min(crop_w, w))
        crop_h = max(1, min(crop_h, h))

        x0 = (w - crop_w) // 2
        y0 = (h - crop_h) // 2
        cropped = cv_img[y0:y0 + crop_h, x0:x0 + crop_w]
        zoom_img = cv2.resize(cropped, (w, h), interpolation=cv2.INTER_LINEAR)

        wide_msg = self.bridge.cv2_to_imgmsg(cv_img, encoding='bgr8')
        wide_msg.header = msg.header
        self.wide_pub.publish(wide_msg)

        zoom_msg = self.bridge.cv2_to_imgmsg(zoom_img, encoding='bgr8')
        zoom_msg.header = msg.header
        self.zoom_pub.publish(zoom_msg)


def main(args=None):
    rclpy.init(args=args)
    node = CameraZoomTransformer()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
