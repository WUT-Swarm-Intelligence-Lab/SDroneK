from collections.abc import Callable

from src.camera_config import CameraConnectionConfig
from src.connection_state import ConnectionStateEvent


class CameraFrameData:
    pass


class CameraConnection:
    def __init__(
        self,
        camera_connection_config: CameraConnectionConfig,
        connection_state_listener: Callable[[ConnectionStateEvent], None] | None,
        read_frame_listener: Callable[[CameraFrameData], None] | None,
    ):
        pass

    def connect(self) -> None:
        raise NotImplementedError()

    def disconnect(self) -> None:
        raise NotImplementedError()
