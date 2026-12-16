import queue
from time import sleep
from cflib.crtp import init_drivers
from connection_state import ConnectionState, ConnectionStateEvent
from drone_config import DroneConnectionConfig
from drone_connection import DroneConnection
from integral import AccelIntegrator, Vec3
from movement_controller import SyncMovementController
from position import Position
from cflib.crtp import scan_interfaces
from cflib.crazyflie.log import LogConfig
from cflib.crazyflie import Crazyflie

ACC_THRESHOLD = 0.005
SAMPLING_TIME_MS = 100


def stabilize_move(cf: Crazyflie, position_from_acc: Vec3):
    print(f'xxx: {position_from_acc}')
    cf.high_level_commander.go_to(-position_from_acc.x, -position_from_acc.y, 0.5, 0, SAMPLING_TIME_MS / 1000, relative=False, linear=False)


class ContinuousIntegrator:
    def __init__(self):
        self.integrator = AccelIntegrator(
            remove_gravity=True,
            estimate_bias=False,
            bias_samples=0,
        )
        self.latest_velocity = Vec3()
        self.latest_position = Vec3()
        self.sample_count = 0

    def on_accel_data(self, timestamp, data: Position, logconf):
        """Called on cflib radio thread for every log packet."""
        ax = data.x
        ay = data.y
        az = data.z

        # feed the sample; timestamp is in milliseconds from cflib
        v, p = self.integrator.update_g(ax, ay, az, timestamp / 1000.0)

        self.latest_velocity = v
        self.latest_position = p
        print(f'vel: {self.latest_velocity}')
        print(f'pos: {self.latest_position}')
        self.sample_count += 1
        return self.latest_position

c = ContinuousIntegrator()

connected = queue.Queue(maxsize=1)
connection = None


def handle_connection_state_change(state: ConnectionStateEvent, connection: DroneConnection) -> None:
    if state.state.value == ConnectionState.CONNECTED.value:
        connected.put_nowait(object())
    print(state)


def on_acc_data(timestamp: int, data: dict, logblock: object) -> None:
    acc = Position(
        x=data["acc.x"],
        y=data["acc.y"],
        z=data["acc.z"],
    )
    acc = Position(
        0 if ACC_THRESHOLD > abs(acc.x) else acc.x,
        0 if ACC_THRESHOLD > abs(acc.y) else acc.y,
        0 if ACC_THRESHOLD > abs(acc.z) else acc.z
    )
    latest_position = c.on_accel_data(timestamp, acc, logblock)
    connection.call_crazyflie_method(lambda c: stabilize_move(cf=c, position_from_acc=latest_position))

    print(f'acceleration: {acc}')


if __name__ == '__main__':
    init_drivers()
    found_uris = scan_interfaces()
    print(found_uris)
    config = DroneConnectionConfig(uri_to_connect='radio://0/80/2M')
    connection: DroneConnection | None = None
    connection = DroneConnection(config, lambda state: handle_connection_state_change(state, connection)) # type: ignore
    connection = connection
    connection.connect()
    connected.get()
    sleep(2)
    x = SyncMovementController(connection)
    x.takeoff(height_m=0.5, duration_s=2)
    acc_log = LogConfig(name="acc", period_in_ms=SAMPLING_TIME_MS)
    acc_log.add_variable("acc.y", "float")
    acc_log.add_variable("acc.x", "float")
    acc_log.add_variable("acc.z", "float")
    acc_log.data_received_cb.add_callback(on_acc_data)
    connection.add_logging_for_drone(acc_log)
    # connection.call_crazyflie_method(lambda)

    sleep(20)
    connection.call_crazyflie_method(lambda cf: cf.high_level_commander.land(0.0, 0.5))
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
