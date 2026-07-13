"""PAP device communication packet parser.

* :func:`parse_daily_summary` decodes a daily statistics packet (stored
  Base64-encoded) into a :class:`DailySummary`.
* :func:`parse_realtime_session` decodes a realtime packet (stored
  hex-encoded) into a :class:`RealtimeSession`.

Ref: Device Communication Spec v1.9
"""

from __future__ import annotations

import base64
import struct
from dataclasses import dataclass

MAGIC = 0xAA
DAILY_COMMAND = b"\x05\x0a"
REALTIME_COMMAND = b"\x06\x01"

_FRAME = struct.Struct("<BHB")

_DAILY_HEAD = struct.Struct("<2s11sBHBB2s")
_DAILY_BLOCK = struct.Struct("<HH11IQ")

_REALTIME_HEAD = struct.Struct("<2s11sBHBBBBBHH")
_SAMPLE = struct.Struct("<HB")

_PRESSURE_PER_CMH2O = 10
_SAMPLE_RATE_PER_HZ = 10


@dataclass
class DailySummary:
    """Decoded daily statistics for a single recording day."""

    serial_number: str
    year: int
    month: int
    day: int
    used: int
    days_ge4h: int
    osa: int
    hi: int
    boit: int
    csa: int
    csr: int
    snore: int
    leak_litres: float
    use_seconds: int
    p90_inhale_cmh2o: float
    p90_exhale_cmh2o: float
    cnt: int
    timemark: int


@dataclass
class RealtimeSession:
    """Decoded realtime pressure/flow session.

    ``pressures_cmh2o`` and ``flows_lpm`` are parallel lists, one entry per
    sample, in recording order.
    """

    serial_number: str
    year: int
    month: int
    day: int
    hour: int
    minute: int
    second: int
    sample_count: int
    sample_rate_hz: float
    pressures_cmh2o: list  # list[float]
    flows_lpm: list  # list[int]


def _payload(packet: bytes) -> bytes:
    """Validate the shared frame and return the payload (byte 4 onward)."""
    if len(packet) < _FRAME.size:
        raise ValueError("packet is shorter than the frame header")
    marker, length, stored_checksum = _FRAME.unpack_from(packet, 0)
    if marker != MAGIC:
        raise ValueError("bad start marker")
    body = packet[_FRAME.size:]
    if len(body) != length:
        raise ValueError("payload length mismatch")
    if sum(body) & 0xFF != stored_checksum:
        raise ValueError("checksum mismatch")
    return body


def parse_daily_summary(encoded: str) -> DailySummary:
    """Parse a Base64-encoded daily statistics packet."""
    body = _payload(base64.b64decode(encoded))
    if len(body) != _DAILY_HEAD.size + _DAILY_BLOCK.size:
        raise ValueError("unexpected daily statistics payload length")
    command, serial, _zero, year, month, day, _reserved = _DAILY_HEAD.unpack_from(body, 0)
    if command != DAILY_COMMAND:
        raise ValueError("not a daily statistics packet")
    (
        used,
        days_ge4h,
        osa,
        hi,
        boit,
        csa,
        csr,
        snore,
        leak,
        usetime,
        p90_inhale,
        p90_exhale,
        cnt,
        timemark,
    ) = _DAILY_BLOCK.unpack_from(body, _DAILY_HEAD.size)
    return DailySummary(
        serial_number=serial.decode("ascii"),
        year=year,
        month=month,
        day=day,
        used=used,
        days_ge4h=days_ge4h,
        osa=osa,
        hi=hi,
        boit=boit,
        csa=csa,
        csr=csr,
        snore=snore,
        leak_litres=float(leak),
        use_seconds=usetime,
        p90_inhale_cmh2o=p90_inhale / _PRESSURE_PER_CMH2O,
        p90_exhale_cmh2o=p90_exhale / _PRESSURE_PER_CMH2O,
        cnt=cnt,
        timemark=timemark,
    )


def parse_realtime_session(encoded: str) -> RealtimeSession:
    """Parse a hex-encoded realtime pressure/flow packet."""
    body = _payload(bytes.fromhex(encoded))
    if len(body) < _REALTIME_HEAD.size:
        raise ValueError("packet is shorter than the realtime header")
    (
        command,
        serial,
        _zero,
        year,
        month,
        day,
        hour,
        minute,
        second,
        sample_count,
        raw_sample_rate,
    ) = _REALTIME_HEAD.unpack_from(body, 0)
    if command != REALTIME_COMMAND:
        raise ValueError("not a realtime packet")
    start = _REALTIME_HEAD.size
    end = start + _SAMPLE.size * sample_count
    if len(body) < end:
        raise ValueError("packet is shorter than its declared sample count")
    if len(body) > end:
        raise ValueError("packet has trailing bytes after the declared samples")
    samples = list(_SAMPLE.iter_unpack(body[start:end]))
    pressures = [pressure / _PRESSURE_PER_CMH2O for pressure, _flow in samples]
    flows = [flow for _pressure, flow in samples]
    return RealtimeSession(
        serial_number=serial.decode("ascii"),
        year=year,
        month=month,
        day=day,
        hour=hour,
        minute=minute,
        second=second,
        sample_count=sample_count,
        sample_rate_hz=raw_sample_rate / _SAMPLE_RATE_PER_HZ,
        pressures_cmh2o=pressures,
        flows_lpm=flows,
    )
