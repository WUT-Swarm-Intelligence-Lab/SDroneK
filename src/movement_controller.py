import threading
import time
from typing import Callable, Optional

from drone_connection import DroneConnection
from position import Position

FINISH_MARGIN_PERCENTAGE = 100
FINISH_MARGIN_S = 0.5


class MovementController:
    def __init__(
        self,
        drone_connection: DroneConnection,
        finish_move_listener: Optional[Callable[[None], None]] = None,
    ):
        self.__drone_connection = drone_connection
        self.__finish_move_listener = finish_move_listener

        self.__is_moving: bool = False
        self.__movement_lock = threading.Lock()
        self.__finish_timer: Optional[threading.Timer] = None

        self.__movement_generation: int = 0

    def takeoff(self, height_m: float, duration_s: float):
        self.__begin_movement(
            duration_s,
            lambda cf: cf.high_level_commander.takeoff(height_m, duration_s),
        )

    def land(self, height_m: float, duration_s: float):
        self.__begin_movement(
            duration_s,
            lambda cf: cf.high_level_commander.land(height_m, duration_s),
        )

    def move_to(self, position: Position, yaw: float, duration_s: float):
        self.__begin_movement(
            duration_s,
            lambda cf: cf.high_level_commander.go_to(
                position.x, position.y, position.z, yaw, duration_s
            ),
        )

    def move_by(self, current_position: Position, x: float, y: float, z: float,
                duration_s: float):
        self.move_to(
            Position(current_position.x + x,
                     current_position.y + y,
                     current_position.z + z),
            yaw=0.0, duration_s=duration_s,
        )

    def rotate(self, current_position: Position, angle: float,
               duration_s: float):
        self.__begin_movement(
            duration_s,
            lambda cf: cf.high_level_commander.go_to(
                current_position.x, current_position.y, current_position.z,
                angle, duration_s,
            ),
        )

    def is_moving(self) -> bool:
        with self.__movement_lock:
            return self.__is_moving

    def __begin_movement(self, duration_s: float, crazyflie_method: Callable):
        with self.__movement_lock:
            if self.__is_moving:
                return
            self.__is_moving = True
            self.__movement_generation += 1
            generation = self.__movement_generation

        def _dispatch_and_arm(crazyflie):
            crazyflie_method(crazyflie)
            self.__start_finish_move_timer(generation, duration_s)

        self.__drone_connection.call_crazyflie_method(_dispatch_and_arm)

    def __start_finish_move_timer(self, generation: int, duration_s: float):
        with self.__movement_lock:
            if generation != self.__movement_generation:
                return
            if not self.__is_moving:
                return

            if self.__finish_timer is not None:
                self.__finish_timer.cancel()

            self.__finish_timer = threading.Timer(
                duration_s + (duration_s * FINISH_MARGIN_PERCENTAGE / 100.0) + FINISH_MARGIN_S,
                self.__on_finish_timer,
                args=(generation,),
            )
            self.__finish_timer.daemon = True
            self.__finish_timer.start()

    def __on_finish_timer(self, generation: int):
        with self.__movement_lock:
            if generation != self.__movement_generation:
                return
            if not self.__is_moving:
                return
            self.__is_moving = False
            self.__finish_timer = None

        if self.__finish_move_listener is not None:
            self.__finish_move_listener()


class SyncMovementController:
    def __init__(self, drone_connection: DroneConnection):
        self.__movement_controller = MovementController(drone_connection, self.__on_movement_finished)
        self.__movement_lock = threading.Lock()
        self.__movement_finished_event = threading.Event()

    def takeoff(self, height_m: float, duration_s: float):
        with self.__movement_lock:
            self.__movement_finished_event.clear()
            self.__movement_controller.takeoff(height_m, duration_s)
            self.__movement_finished_event.wait()

    def land(self, height_m: float, duration_s: float):
        with self.__movement_lock:
            self.__movement_finished_event.clear()
            self.__movement_controller.land(height_m, duration_s)
            self.__movement_finished_event.wait()

    def move_to(self, position: Position, yaw: float, duration_s: float):
        with self.__movement_lock:
            self.__movement_finished_event.clear()
            self.__movement_controller.move_to(position, yaw, duration_s)
            self.__movement_finished_event.wait()

    def move_by(self, current_position: Position, x: float, y: float,
                z: float, duration_s: float):
        with self.__movement_lock:
            self.__movement_finished_event.clear()
            self.__movement_controller.move_by(
                current_position, x, y, z, duration_s)
            self.__movement_finished_event.wait()

    def rotate(self, current_position: Position, angle: float,
               duration_s: float):
        with self.__movement_lock:
            self.__movement_finished_event.clear()
            self.__movement_controller.rotate(
                current_position, angle, duration_s)
            self.__movement_finished_event.wait()

    def __on_movement_finished(self):
        self.__movement_finished_event.set()