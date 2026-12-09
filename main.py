import queue
import threading
from time import sleep
from cflib.crtp import init_drivers
from connection_state import ConnectionState, ConnectionStateEvent
from drone_config import DroneConnectionConfig
from drone_connection import DroneConnection
from movement_controller import MovementController, SyncMovementController
from position import Position
from cflib.crtp import scan_interfaces
from cflib.crazyflie.log import LogConfig

connected = queue.Queue(maxsize=1)


def handle_connection_state_change(state: ConnectionStateEvent, connection: DroneConnection) -> None:
    if state.state.value == ConnectionState.CONNECTED.value:
        connected.put_nowait(object())
    print(state)


def on_position_data(timestamp: int, data: dict, logblock: object) -> None:
    position = Position(
            x=data["stateEstimate.x"],
            y=data["stateEstimate.y"],
            z=data["stateEstimate.z"],
        )
    print(position)


if __name__ == '__main__':
    init_drivers()

    found_uris = scan_interfaces()
    print(found_uris)

    config = DroneConnectionConfig(uri_to_connect='radio://0/80/2M/E7E7E7E7E7')
    connection: DroneConnection | None = None
    connection = DroneConnection(
        config, lambda state: handle_connection_state_change(state, connection)
    )
    connection.connect()
    connected.get()

    sleep(1)  # Wait for arming request, this should probably be somewhere else, but for now it is here

    position_log = LogConfig(name="position", period_in_ms=1000)
    position_log.add_variable("stateEstimate.x", "float")
    position_log.add_variable("stateEstimate.y", "float")
    position_log.add_variable("stateEstimate.z", "float")
    position_log.data_received_cb.add_callback(on_position_data)

    connection.add_logging_for_drone(position_log)

    x = SyncMovementController(connection)

    x.takeoff(height_m=0.3, duration_s=5)
    sleep(5)

    x.land(height_m=0.0, duration_s=5)
    sleep(5)

    # print('xxx')
    # for i in range(3):
    #     x.move_to(Position(1.0, 1.0, 1.0), yaw=0.0, duration_s=2)
    #     print('xxx1')
    #     x.move_to(Position(-1.0, 1.0, 1.0), yaw=0.0, duration_s=2)
    #     print('xxx2')
    #     x.move_to(Position(-1.0, -1.0, 1.0), yaw=0.0, duration_s=2)
    #     print('xxx3')
    #     x.move_to(Position(1.0, -1.0, 1.0), yaw=0.0, duration_s=2)
    #     print('xxx4')

    connection.disconnect()
    print("Should disconnect now?")
    sleep(2)
