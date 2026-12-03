from dataclasses import dataclass


@dataclass(frozen=True)
class CameraConnectionConfig:
    ip_address: str
    port: int
