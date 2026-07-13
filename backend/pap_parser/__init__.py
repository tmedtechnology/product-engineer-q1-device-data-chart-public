"""PAP device communication packet parser.

Example::

    from pap_parser import parse_daily_summary
    summary = parse_daily_summary(row["data"])  # row["data"] is Base64 text
    print(summary.use_seconds, summary.leak_litres)
"""

from .parser import (
    DailySummary,
    RealtimeSession,
    parse_daily_summary,
    parse_realtime_session,
)

__all__ = [
    "DailySummary",
    "RealtimeSession",
    "parse_daily_summary",
    "parse_realtime_session",
]
