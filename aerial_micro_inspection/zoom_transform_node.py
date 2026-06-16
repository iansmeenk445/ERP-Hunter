


class CameraZoomTransformer(Node):
    def __init__(self):
        super().__init__('camera_zoom_transformer')

        self.declare_parameter('mission_config_file', '')
        mission_file = self.get_parameter('mission_config_value').value

        self.declare_parameter('wide_view_value', 1.5708)   
        self.declare_parameter('zoom_view_value', 0.16057)

        self.wide_fov = self.get_parameter('wide_view_value').value
        self.zoom_fov = self.get_parameter('zoom_view_value').value

        with open(mission_config, 'r') as f:
            cfg = yaml.safe_load(f) or {}
        
        input_cfg = cfg.get('input', {})
        nav_topic = input_cfg.get('nav_rgb_topic', input_cfg.get('nav_image_topic', '/nav_cam/rgb_image/image_raw'))

        self.subscription = self.create_subscription(
            Image,
            nav_topic,
            self.image_callback,
            10
        )

