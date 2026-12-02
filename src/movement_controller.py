from collections.abc import Callable

from src.drone_connection import DroneConnection
from src.position import Position

# class should check if only one move action is happening
class MovementController:
    def __init__(
        self,
        drone_connection: DroneConnection,
        movement_state_listener: Callable[[bool], None] | None,
        # param indicating if drone is moving or not. Should be called on movement start and end
    ):
        self.__drone_connection = drone_connection
        self.__movement_state_listener = movement_state_listener

    def initialize(self):
        pass

    def takeoff(self):
        self.__drone_connection.call_crazyflie_method(lambda crazyflie: crazyflie.high_level_commander.takeoff(1, 2))
        pass

    def land(self):
        self.__drone_connection.call_crazyflie_method(lambda crazyflie: crazyflie.high_level_commander.land(1, 2))
        pass

    def move_by(self, current_position: Position, x: float, y: float, z: float):
        pass

    def move_to(self, position: Position):
        self.__drone_connection.call_crazyflie_method(lambda crazyflie: crazyflie.high_level_commander.go_to(position.x, position.y, position.z, 0, 2))
        pass

    def rotate(self, current_position: Position, angle: float):
        pass
