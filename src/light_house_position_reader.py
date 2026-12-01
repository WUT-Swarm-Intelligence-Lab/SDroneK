from collections.abc import Callable

from src.drone_connection import DroneConnection
from src.position import Position

# class should read position from lighthouse and call listener with new position
# maybe this class should also read estimated position from drone, and handle everything related to position. If it's case then obviously change name of class to for example PositionReader
class LightHousePositionReader:
    def __init__(
        self,
        drone_connection: DroneConnection,
        position_listener: Callable[[Position], None] | None,
    ):
        pass

    def initialize(self):
        pass
