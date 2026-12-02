import socket

import pytest

from src.camera_config import CameraConnectionConfig
from src.camera_connection import CameraConnection
from src.connection_state import ConnectionState, ConnectionStateEvent


def _camera(port: int, events: list[ConnectionStateEvent]) -> CameraConnection:
    return CameraConnection(
        CameraConnectionConfig("127.0.0.1", port), events.append, None
    )


def _assert_closed_by_client(peer: socket.socket) -> None:
    peer.settimeout(1)
    assert peer.recv(1) == b""


def test_connect_emits_connecting_and_connected():
    events = []
    with socket.create_server(("127.0.0.1", 0)) as server:
        conn = _camera(server.getsockname()[1], events)
        conn.connect()
        states = [e.state for e in events]
        conn.disconnect()

    assert states == [ConnectionState.CONNECTING, ConnectionState.CONNECTED]


def test_disconnect_closes_socket_and_emits_disconnected():
    events = []
    with socket.create_server(("127.0.0.1", 0)) as server:
        conn = _camera(server.getsockname()[1], events)
        conn.connect()
        peer, _ = server.accept()
        events.clear()
        conn.disconnect()
        with peer:
            _assert_closed_by_client(peer)

    assert [e.state for e in events] == [ConnectionState.DISCONNECTED]


def test_connect_failure_raises_and_emits_disconnected():
    events = []
    with socket.socket() as not_listening:
        not_listening.bind(("127.0.0.1", 0))
        conn = _camera(not_listening.getsockname()[1], events)
        with pytest.raises(OSError):
            conn.connect()

    assert [e.state for e in events] == [
        ConnectionState.CONNECTING,
        ConnectionState.DISCONNECTED,
    ]


def test_listener_error_on_connected_closes_socket():
    def listener(event: ConnectionStateEvent) -> None:
        if event.state == ConnectionState.CONNECTED:
            raise RuntimeError

    with socket.create_server(("127.0.0.1", 0)) as server:
        conn = CameraConnection(
            CameraConnectionConfig("127.0.0.1", server.getsockname()[1]),
            listener,
            None,
        )
        with pytest.raises(RuntimeError):
            conn.connect()
        peer, _ = server.accept()
        with peer:
            _assert_closed_by_client(peer)


def test_with_disconnects_on_exception():
    events = []
    with socket.create_server(("127.0.0.1", 0)) as server:
        conn = _camera(server.getsockname()[1], events)
        with pytest.raises(RuntimeError), conn:
            raise RuntimeError
        peer, _ = server.accept()
        with peer:
            _assert_closed_by_client(peer)

    assert [e.state for e in events] == [
        ConnectionState.CONNECTING,
        ConnectionState.CONNECTED,
        ConnectionState.DISCONNECTED,
    ]
