from src.camera_config import CameraConnectionConfig


from dataclasses import dataclass


@dataclass
class DroneConnectionConfig:
    uri_to_connect: str


class DroneConfig:
    def __init__(
        self,
        drone_connection_config: DroneConnectionConfig,
        camera_connection_config: CameraConnectionConfig,
    ):
        pass
