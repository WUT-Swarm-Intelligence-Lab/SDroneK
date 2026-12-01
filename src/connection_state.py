from dataclasses import dataclass
from enum import Enum


class ConnectionState(Enum):
    DISCONNECTED = 0
    CONNECTING = 1
    CONNECTED = 2
    RECCONTECTING = 3


@dataclass(frozen=True)
class ConnectionStateEvent:
    state: ConnectionState
