from collections.abc import Callable

from src.connection_state import ConnectionStateEvent
from src.drone_config import DroneConnectionConfig


class DroneConnection:
    def __init__(
        self,
        drone_connection_config: DroneConnectionConfig,
        connection_state_listener: Callable[[ConnectionStateEvent], None] | None,
    ):
        # cf object creation here here
        pass

    def connect(self) -> None:
        raise NotImplementedError()

    def disconnect(self) -> None:
        raise NotImplementedError()
