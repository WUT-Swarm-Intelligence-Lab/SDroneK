from collections.abc import Callable
from time import sleep
from apscheduler.executors.pool import ThreadPoolExecutor
import threading

from position import Position

from src.connection_state import ConnectionState, ConnectionStateEvent
from src.drone_config import DroneConnectionConfig

from cflib.crazyflie import Crazyflie
from cflib.crazyflie.localization import LocalizationPacket

from apscheduler.schedulers.background import BackgroundScheduler
from cflib.crazyflie.log import LogConfig


class DroneConnection:
    def __init__(
        self,
        drone_connection_config: DroneConnectionConfig,
        connection_state_listener: Callable[[ConnectionStateEvent], None] | None,
        # all callback should have setter and remove calls
        # two callback for position data, one for estimated position and one for lighthouse position
    ):
        self.__drone_connection_config = drone_connection_config
        self.__connection_state_listener = connection_state_listener
        self.__connection_state = ConnectionState.DISCONNECTED
        self.__connection_initialized = threading.Event()
        executors = {
            'default': ThreadPoolExecutor(1)
        }
        self.__scheduler = BackgroundScheduler(executors=executors)
        self.__scheduler.start()
        self.__crazyflie = Crazyflie()

    def connect(self) -> None:
        # if self.__connection_initialized.is_set():
        #     raise Exception("Drone is already connected")
        # XXX some timout scheduled in other thread, cause in crazyflie some part of creating connection could be blocking call, so we need to run it in other thread
        self.__scheduler.add_job(self.__create_connection)

    def disconnect(self) -> None:
        # if not self.__connection_initialized:
        #     raise Exception("Drone is not connected")
        self.__scheduler.add_job(self.__close_connection, next_run_time=None)

    def call_crazyflie_method(self, function_to_call: Callable[[Crazyflie], None]) -> None:
        def call_function() -> None:
            if self.__connection_state == ConnectionState.CONNECTED:
                function_to_call(self.__crazyflie)
        self.__scheduler.add_job(call_function)

    def __create_connection(self) -> None:
        def fully_connected_handler(link_uri: str) -> None:
            self.__scheduler.add_job(lambda: self.__on_connected(link_uri))

        def connection_failed_handler(link_uri: str, message: str) -> None:
            self.__scheduler.add_job(lambda: self.__on_connection_failed(link_uri, message))

        def disconnected_handler(link_uri: str, message: str) -> None:
            self.__scheduler.add_job(lambda: self.__on_disconnected(link_uri))

        def lighthouse_position_received_handler(position: LocalizationPacket) -> None:
            self.__scheduler.add_job(lambda: self.__on_lighthouse_position_received(position))

        self.__crazyflie.connected.add_callback(fully_connected_handler)
        self.__crazyflie.connection_failed.add_callback(connection_failed_handler)
        self.__crazyflie.connection_lost.add_callback(disconnected_handler)
        self.__crazyflie.loc.receivedLocationPacket.add_callback(lighthouse_position_received_handler)

        self.__change_connection_state(ConnectionState.CONNECTING)
        self.__crazyflie.open_link(self.__drone_connection_config.uri_to_connect)

    def __on_connected(self, link_uri: str) -> None:
        self.__crazyflie.supervisor.send_arming_request(True)
        self.__change_connection_state(ConnectionState.CONNECTED)

    def __on_connection_failed(self, link_uri: str, message: str) -> None:
        self.__change_connection_state(ConnectionState.DISCONNECTED)

    def __on_disconnected(self, link_uri: str) -> None:
        self.__change_connection_state(ConnectionState.DISCONNECTED)

    def __on_lighthouse_position_received(self, position: LocalizationPacket) -> None:
        pass

    def add_logging_for_drone(self, log_config: LogConfig) -> None:
        def add_log_config():
            if self.__connection_state == ConnectionState.CONNECTED:
                self.__crazyflie.log.add_config(log_config)
                log_config.start()
        self.__scheduler.add_job(add_log_config)

    def __change_connection_state(self, new_state: ConnectionState) -> None:
        self.__connection_state = new_state
        if self.__connection_state_listener is not None:
            self.__connection_state_listener(ConnectionStateEvent(new_state))

    def __close_connection(self) -> None:
        self.__crazyflie.close_link()
        sleep(1)
