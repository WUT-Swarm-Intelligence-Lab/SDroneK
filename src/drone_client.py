from connection_state import ConnectionStateEvent
from src.camera_connection import CameraConnection
from src.drone_connection import DroneConnection
from src.light_house_position_reader import LightHousePositionReader
from src.movement_controller import MovementController
from src.position import Position
from drone_config import DroneConfig


class DroneClient():
    def __init__(self, drone_config: DroneConfig,
                 drone_connection_state_listener: callable[ConnectionStateEvent] | None,
                 camera_connection_state_listener: callable[ConnectionStateEvent] | None,
                 camera_frame_data_listener: callable[CameraConnection] | None,
                 drone_ended_movement_listener: callable[None] | None):
        self.__drone_connection_state_listener = drone_connection_state_listener
        self.__camera_connection_state_listener = camera_connection_state_listener
        self.__drone_ended_movement_listener = drone_ended_movement_listener

        self.__drone_connection: DroneConnection | None = None
        self.__camera_connection: CameraConnection | None = None

        self.__movement_controller: MovementController | None = None
        self.__light_house_position_reader: LightHousePositionReader | None = None

        self.__drone_estimated_position: Position | None = None
        self.__drone_ligthouse_position: Position | None = None

    def initialize(self) -> None:
        "XXX driver init here? If it's case there should be a global var which store if it was initialized or not"
        "XXX function for connecting drone and camera"
        raise NotImplementedError()

    def reconnect_drone(self) -> None:
        raise NotImplementedError()

    def reconnect_camera(self) -> None:
        raise NotImplementedError()

    def disconnect(self) -> None:
        """After calling this method drone should be disconnected and not able to connect again"""
        raise NotImplementedError()

    def is_moving(self) -> bool:
        raise NotImplementedError()

    @property
    def drone_estimated_postion(self):
        raise NotImplementedError()

    @property
    def drone_light_house_posisition(self):
        raise NotImplementedError()

    def takeoff(self):
        raise NotImplementedError()

    def land(self):
        raise NotImplementedError()

    def move_by(self, x: float, y: float, z: float):
        raise NotImplementedError()

    def move_to(self, position):
        raise NotImplementedError()

    def rotate(self, angle: float):
        raise NotImplementedError()

