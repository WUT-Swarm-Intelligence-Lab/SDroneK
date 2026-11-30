from enum import Enum
from dataclasses import dataclass


class ConnectionState(Enum):
    DISCONNECTED = 0
    CONNECTING = 1
    CONNECTED = 2
    RECCONTECTING = 3


@dataclass(frozen=True)
class ConnectionStateEvent:
    state: ConnectionState