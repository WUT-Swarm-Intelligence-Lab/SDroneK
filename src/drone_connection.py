from collections.abc import Callable
import threading

from src.connection_state import ConnectionStateEvent
from src.drone_config import DroneConnectionConfig

from cflib.crazyflie import Crazyflie
from cflib.crazyflie.localization import LocalizationPacket

from apscheduler.schedulers.background import BackgroundScheduler


class DroneConnection:
    def __init__(
        self,
        drone_connection_config: DroneConnectionConfig,
        connection_state_listener: Callable[[ConnectionStateEvent], None] | None,
        # all callback should have setter and remove calls
        # two callback for position data, one for estimated position and one for lighthouse position
    ):
        self.__connection_initialized = threading.Event()
        self.__scheduler = BackgroundScheduler()

    def connect(self) -> None:
        if self.__connection_initialized.is_set():
            raise Exception("Drone is already connected")
        # XXX some timout scheduled in other thread, cause in crazyflie some part of creating connection could be blocking call, so we need to run it in other thread
        self.__scheduler.add_job(self.__create_connection, next_run_time=None)

    def disconnect(self) -> None:
        if not self.__connection_initialized:
            raise Exception("Drone is not connected")
        self.__scheduler.add_job(self.__close_connection, next_run_time=None)

    def call_crazyflie_method(self, function_to_call: Callable[[Crazyflie], None]) -> None:
        # XXX
        pass

    def __create_connection(self) -> None:
        self.__crazyflie = Crazyflie()
        self.__crazyflie.fully_connected.add_callback(self.__on_connected)
        self.__crazyflie.connection_failed.add_callback(self.__on_connection_failed)
        self.__crazyflie.disconnected.add_callback(self.__on_disconnected)
        self.__crazyflie.loc.receivedLocationPacket.add_callback(self.__on_lighthouse_position_received)

        self.__crazyflie.open_link(self.drone_connection_config.uri_to_connect)

    def __on_connected(self, link_uri: str) -> None:
        pass

    def __on_connection_failed(self, link_uri: str, message: str) -> None:
        pass

    def __on_disconnected(self, link_uri: str) -> None:
        pass

    def __on_lighthouse_position_received(self, position: LocalizationPacket) -> None:
        pass

    def __close_connection(self) -> None:
        self.__crazyflie.close_link()