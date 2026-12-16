from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import List, Optional, Sequence, Tuple

G = 9.80665  # m/s^2
AIR_FRICTION = 1
SPEED_THRESHOLD = 0.00

@dataclass
class Vec3:
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0

    def __add__(self, o: "Vec3") -> "Vec3":
        return Vec3(self.x + o.x, self.y + o.y, self.z + o.z)

    def __sub__(self, o: "Vec3") -> "Vec3":
        return Vec3(self.x - o.x, self.y - o.y, self.z - o.z)

    def __mul__(self, s: float) -> "Vec3":
        return Vec3(self.x * s, self.y * s, self.z * s)

    def __truediv__(self, s: float) -> "Vec3":
        return Vec3(self.x / s, self.y / s, self.z / s)

    def norm(self) -> float:
        return math.sqrt(self.x * self.x + self.y * self.y + self.z * self.z)

    def as_tuple(self) -> Tuple[float, float, float]:
        return (self.x, self.y, self.z)

    def __repr__(self) -> str:
        return f"Vec3({self.x:+.4f}, {self.y:+.4f}, {self.z:+.4f})"


class TrapezoidalIntegrator:
    """
    Stateful trapezoidal integrator.

    Call `update(accel, t)` for every sample. It returns (velocity, position)
    at that time. The first call initializes the state and returns zeros.
    """

    def __init__(self) -> None:
        self.velocity = Vec3()
        self.position = Vec3()
        self._last_accel: Optional[Vec3] = None
        self._last_t: Optional[float] = None

    def reset(self) -> None:
        self.velocity = Vec3()
        self.position = Vec3()
        self._last_accel = None
        self._last_t = None

    def update(self, accel: Vec3, t: float) -> Tuple[Vec3, Vec3]:
        if self._last_t is None:
            self._last_accel = accel
            self._last_t = t
            return self.velocity, self.position

        dt = t - self._last_t
        if dt <= 0.0:
            # Out-of-order or duplicate timestamp: ignore.
            return self.velocity, self.position

        # Trapezoidal rule: v[k] = v[k-1] + (a[k-1] + a[k]) / 2 * dt
        avg_accel = (self._last_accel + accel) / 2.0
        self.velocity = self.velocity + avg_accel * dt
        self.velocity *= AIR_FRICTION * dt
        self.velocity = Vec3(
            0 if SPEED_THRESHOLD > abs(self.velocity.x) else self.velocity.x,
            0 if SPEED_THRESHOLD > abs(self.velocity.y) else self.velocity.y,
            0 if SPEED_THRESHOLD > abs(self.velocity.z) else self.velocity.z
        )

        # Same rule for position: p[k] = p[k-1] + (v[k-1] + v[k]) / 2 * dt
        # NOTE: uses the *previous* velocity, not the one just computed.
        # XXX 2. probably it should be move before the velocity update. To correctly use prev_velocity and don't have false value.
        prev_velocity = self.velocity - avg_accel * dt
        avg_velocity = (prev_velocity + self.velocity) / 2.0
        self.position = self.position + avg_velocity * dt

        self._last_accel = accel
        self._last_t = t
        return self.velocity, self.position


class AccelIntegrator:
    """
    Higher-level wrapper:
      - converts G -> m/s^2
      - optionally removes gravity from Z
      - optionally estimates and removes per-axis bias
      - optionally resets to zero when the drone is stationary (ZUPT)
    """

    def __init__(
        self,
        gravity_g: float = 1.0,
        remove_gravity: bool = True,
        estimate_bias: bool = False,
        bias_samples: int = 50,
    ) -> None:
        self.remove_gravity = remove_gravity
        self.gravity_g = gravity_g
        self.estimate_bias = estimate_bias
        self.bias_samples = bias_samples

        self._bias = Vec3()
        self._bias_buffer: List[Vec3] = []
        self._integrator = TrapezoidalIntegrator()
        self._t0: Optional[float] = None

    def reset(self) -> None:
        self._integrator.reset()
        self._t0 = None

    def zero_velocity(self) -> None:
        """Call when the drone is known to be stationary (ZUPT)."""
        self._integrator.velocity = Vec3()

    def update_g(self, ax_g: float, ay_g: float, az_g: float, t: float) -> Tuple[Vec3, Vec3]:
        """Feed one sample in G units. Returns (velocity, position)."""
        accel = Vec3(ax_g, ay_g, az_g)

        if self.remove_gravity:
            accel.z -= self.gravity_g

        # Convert G -> m/s^2 AFTER gravity removal (equivalent either way).
        # XXX 1. it's look suspicious. Test with removed multiply by G and see if it works better.
        accel = accel * G

        # Bias estimation: average the first N samples (assumed stationary).
        if self.estimate_bias:
            if len(self._bias_buffer) < self.bias_samples:
                self._bias_buffer.append(accel)
                if len(self._bias_buffer) == self.bias_samples:
                    total = Vec3()
                    for a in self._bias_buffer:
                        total = total + a
                    self._bias = total / float(self.bias_samples)
                # While calibrating, emit zeros — no integration yet.
                return Vec3(), Vec3()

            accel = accel - self._bias

        # Normalize timestamps to start at 0 for numerical stability.
        if self._t0 is None:
            self._t0 = t
        t_norm = t - self._t0

        return self._integrator.update(accel, t_norm)


# ----------------------------------------------------------------------
# Batch helper — useful for offline analysis of a recorded log
# ----------------------------------------------------------------------
def integrate_series(
    samples: Sequence[Tuple[float, float, float, float]],
    remove_gravity: bool = True,
    estimate_bias: bool = True,
    bias_samples: int = 50,
) -> List[Tuple[float, Vec3, Vec3]]:
    """
    samples: sequence of (t, ax_g, ay_g, az_g)

    Returns a list of (t, velocity, position) tuples.
    """
    calc = AccelIntegrator(
        remove_gravity=remove_gravity,
        estimate_bias=estimate_bias,
        bias_samples=bias_samples,
    )
    out = []
    for t, ax, ay, az in samples:
        v, p = calc.update_g(ax, ay, az, t)
        out.append((t, v, p))
    return out