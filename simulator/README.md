# Simulator Setup

This uses the [CrazySim](https://github.com/gtfactslab/CrazySim) simulator with [Gazebo](https://gazebosim.org/home) as a backend. [The `start.sh` script](./start.sh) uses the CrazySim instructions to set up the container. 

In order to connect to the simulated drone use address `udp://127.0.0.1:19850` instead of the standard radio address.

## Prerequisites

Enter all commands from the root of the repository.

### Linux

On Linux [Docker Engine](https://docs.docker.com/engine/) is recommended instead of Docker Desktop. Docker Desktop may cause problems with GUI mode (because of how Docker Desktop handles window system permissions). If you are not using Docker Engine and X11 Window System, GUI mode may not work.

Before continuing ensure the docker daemon is running:

```bash
systemctl status docker
```

### Windows

Windows does not support GUI mode, you can only run the simulator in Headless mode.

Before continuing ensure the docker daemon is running by checking whether Docker Desktop is up and running.

### Building the image

Regardless of your operating system you must build the image:

```bash
docker compose build
```

## Launching in GUI Mode (Linux only)

GUI Mode launches the simulator in a window on your own PC. In order to launch the simulator in this mode, your window system must allow docker:

```bash
xhost +local:docker
```

Then you can run:

```bash
docker compose run --rm --service-ports crazysim /simulator/start.sh
```

A window with the `Gazebo` simulator should appear on your screen.

## Launching in Headless Mode

Headless Mode launches the simulator without a GUI window. It's meant to be used in automated testing. In order to launch the simulator in headless mode you must provide the `--headless` argument as below:

```bash
docker compose run --rm --service-ports crazysim /simulator/start.sh --headless
```

## Using custom worlds

The simulator allows you to provide custom worlds. In order to use them, you must place your world files inside `SDroneK/simulator/custom_worlds/`. These must not be in any subdirectories.

Then you can use the `--world` argument as below:

```bash
docker compose run --rm --service-ports crazysim /simulator/start.sh --world your_world
```

Notice that the world is not a path but a name. Due to how `CrazySim` handles passing worlds this must be only the name part of the filename, without the extension (`your_world.sdf` will not work). It also cannot contain any subdirectories (you cannot pass `subdir/your_world`).