\
from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Callable, Dict, Optional

from .thesaurus import DEVICE_NAMES, HEADERS

log = logging.getLogger("cctalk")

@dataclass(frozen=True)
class Packet:
    handler_header: int
    dst: int
    src: int
    header: int
    data: bytes
    raw: bytes
    uses_crc16: bool

    @property
    def is_request(self) -> bool:
        # in the original project src==0x01 (Master) indicates a request from Master to device
        return self.src == 0x01

    @property
    def header_name(self) -> str:
        return HEADERS.get(self.header, "Unknown")

    def pretty(self) -> str:
        return self.raw.hex("-").upper()

Handler = Callable[[Packet], None]

class Dispatcher:
    def __init__(self) -> None:
        self._handlers: Dict[int, Handler] = {}

    def register(self, header: int, handler: Handler) -> None:
        self._handlers[int(header) & 0xFF] = handler

    def dispatch(self, pkt: Packet) -> None:
        # Fallback interpreter (like your C#)
        src_name = DEVICE_NAMES.get(pkt.src, f"Unknown(0x{pkt.src:02X})")
        dst_name = DEVICE_NAMES.get(pkt.dst, f"Unknown(0x{pkt.dst:02X})")

        log.info(
            "ccTalk %s | %s -> %s | hdr=0x%02X %s | data=%s",
            "REQ" if pkt.is_request else "RSP",
            f"0x{pkt.src:02X} {src_name}",
            f"0x{pkt.dst:02X} {dst_name}",
            pkt.header,
            pkt.header_name,
            pkt.data.hex("-").upper() if pkt.data else ""
        )

        handler = self._handlers.get(int(pkt.handler_header) & 0xFF)
        if not handler:
            log.warning("No handler registered for 0x%02X", int(pkt.handler_header) & 0xFF)
            return
        handler(pkt)
