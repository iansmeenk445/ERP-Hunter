


class CameraZoomTransformer(Node):
    def __init__(self):
        super().__init__('camera_zoom_transformer')

        self.declare_parameter('wide_view_value', 1.5708)   
        self.declare_parameter('zoom_view_value', 0.16057)

        self.wide_fov = self.get_parameter('wide_view_value').value
        self.zoom_fov = self.get_parameter('zoom_view_value').value