from collections.abc import Callable

from src.drone_connection import DroneConnection
from src.position import Position


class MovementController:
    def __init__(
        self,
        drone_connection: DroneConnection,
        movement_state_listener: Callable[[bool], None] | None,
    ):
        self.__drone_connection = drone_connection
        self.__movement_state_listener = movement_state_listener

    def initialize(self):
        pass

    def takeoff(self):
        pass

    def land(self):
        pass

    def move_by(self, current_position: Position, x: float, y: float, z: float):
        pass

    def move_to(self, current_position: Position, position: Position):
        pass

    def rotate(self, current_position: Position, angle: float):
        pass
