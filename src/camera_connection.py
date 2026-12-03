import socket
from collections.abc import Callable
from types import TracebackType
from typing import Final, Self

from src.camera_config import CameraConnectionConfig
from src.connection_state import ConnectionState, ConnectionStateEvent

CONNECT_TIMEOUT_S = 5.0


class CameraFrameData:
    pass


class CameraConnection:
    def __init__(
        self,
        camera_connection_config: CameraConnectionConfig,
        connection_state_listener: Callable[[ConnectionStateEvent], None] | None,
        read_frame_listener: Callable[[CameraFrameData], None] | None,
    ):
        self._config: Final = camera_connection_config
        self._connection_state_listener: Final = connection_state_listener
        self._read_frame_listener: Final = read_frame_listener
        self._sock: socket.socket | None = None

    def connect(self) -> None:
        """Open a TCP connection to the camera; re-raises the error on failure."""
        if self._sock is not None:
            return

        self._notify(ConnectionState.CONNECTING)
        try:
            self._sock = socket.create_connection(
                (self._config.ip_address, self._config.port), CONNECT_TIMEOUT_S
            )
            self._notify(ConnectionState.CONNECTED)
        except BaseException:
            if self._sock is not None:
                self._sock.close()
                self._sock = None
            self._notify(ConnectionState.DISCONNECTED)
            raise

    def disconnect(self) -> None:
        """Close the camera connection; does nothing if not connected."""
        if self._sock is None:
            return

        self._sock.close()
        self._sock = None
        self._notify(ConnectionState.DISCONNECTED)

    def __enter__(self) -> Self:
        self.connect()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.disconnect()

    def _notify(self, state: ConnectionState) -> None:
        if self._connection_state_listener is not None:
            self._connection_state_listener(ConnectionStateEvent(state))
