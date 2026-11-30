
from src.drone_connection import DroneConnection
from src.position import Position


class LightHousePositionReader:
    def __init__(self, drone_connection: DroneConnection, position_listener: callable[Position] | None):
        pass

    def initialize(self):
        pass