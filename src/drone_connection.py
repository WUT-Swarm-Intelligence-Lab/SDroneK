from collections.abc import Callable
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
        self.__scheduler = BackgroundScheduler()
        self.__scheduler.start()
        self._xxx = 0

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
                print('xxx' + str(self._xxx))
                self._xxx += 1
                function_to_call(self.__crazyflie)
        self.__scheduler.add_job(call_function)

    def __create_connection(self) -> None:
        self.__crazyflie = Crazyflie()

        def link_established_handler(link_uri: str) -> None:
            self.__scheduler.add_job(lambda: self.__on_link_established(link_uri))

        def fully_connected_handler(link_uri: str) -> None:
            self.__scheduler.add_job(lambda: self.__on_connected(link_uri))

        def connection_failed_handler(link_uri: str, message: str) -> None:
            self.__scheduler.add_job(lambda: self.__on_connection_failed(link_uri, message))

        def disconnected_handler(link_uri: str, message: str) -> None:
            self.__scheduler.add_job(lambda: self.__on_disconnected(link_uri))

        def lighthouse_position_received_handler(position: LocalizationPacket) -> None:
            self.__scheduler.add_job(lambda: self.__on_lighthouse_position_received(position))

        self.__crazyflie.fully_connected.add_callback(fully_connected_handler)
        self.__crazyflie.link_established.add_callback(link_established_handler)
        self.__crazyflie.connection_failed.add_callback(connection_failed_handler)
        self.__crazyflie.connection_lost.add_callback(disconnected_handler)
        self.__crazyflie.loc.receivedLocationPacket.add_callback(lighthouse_position_received_handler)

        self.__change_connection_state(ConnectionState.CONNECTING)
        self.__crazyflie.open_link(self.__drone_connection_config.uri_to_connect)

    def __on_link_established(self, link_uri: str) -> None:
        self.__change_connection_state(ConnectionState.CONNECTED)

    def __on_connected(self, link_uri: str) -> None:
        print('xxx123123')
        self._start_position_logging()

    def __on_connection_failed(self, link_uri: str, message: str) -> None:
        self.__change_connection_state(ConnectionState.DISCONNECTED)

    def __on_disconnected(self, link_uri: str) -> None:
        self.__change_connection_state(ConnectionState.DISCONNECTED)

    def __on_lighthouse_position_received(self, position: LocalizationPacket) -> None:
        pass

    def _start_position_logging(self) -> None:
        self._position_log = LogConfig(name="position", period_in_ms=1000)
        self._position_log.add_variable("stateEstimate.x", "float")
        self._position_log.add_variable("stateEstimate.y", "float")
        self._position_log.add_variable("stateEstimate.z", "float")
        self._position_log.data_received_cb.add_callback(self.__on_position_data)
        self.__crazyflie.log.add_config(self._position_log)
        self._position_log.start()

    def __on_position_data(self, timestamp: int, data: dict, logblock: object) -> None:
        position = Position(
            x=data["stateEstimate.x"],
            y=data["stateEstimate.y"],
            z=data["stateEstimate.z"],
        )
        print(position)


    def __change_connection_state(self, new_state: ConnectionState) -> None:
        self.__connection_state = new_state
        if self.__connection_state_listener is not None:
            self.__connection_state_listener(ConnectionStateEvent(new_state))

    def __close_connection(self) -> None:
        self.__crazyflie.close_link()