from src.camera_config import CameraConnectionConfig


class DroneConnectionConfig:
    def __init__(self, uri_to_connect: str):
        pass


class DroneConfig:
    def __init__(
        self,
        drone_connection_config: DroneConnectionConfig,
        camera_connection_config: CameraConnectionConfig,
    ):
        pass
