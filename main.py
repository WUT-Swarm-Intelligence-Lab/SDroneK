import threading
from time import sleep
from cflib.crtp import init_drivers
from connection_state import ConnectionState, ConnectionStateEvent
from drone_config import DroneConnectionConfig
from drone_connection import DroneConnection
from movement_controller import MovementController
from position import Position


def xxx(state: ConnectionStateEvent, connection: DroneConnection) -> None:
    if state.state.value == ConnectionState.CONNECTED.value:
        def x():
            print('xxx')
            x = MovementController(connection, None)
            x.takeoff()
            sleep(3)
            x.move_to(position=Position(x=1, y=1, z=1))
            sleep(3)
            x.move_to(position=Position(x=-1, y=1, z=1))
            sleep(3)
            x.move_to(position=Position(x=-1, y=-1, z=1))
            sleep(3)
            x.move_to(position=Position(x=1, y=-1, z=1))
        t = threading.Thread(target=x)
        t.start()          # runs worker() in a new thread
    print(state)


if __name__ == '__main__':
    init_drivers()
    config = DroneConnectionConfig(uri_to_connect='udp://127.0.0.1:19850')
    connection: DroneConnection | None = None
    connection = DroneConnection(config, lambda state: xxx(state, connection))
    connection.connect()
    sleep(10000)