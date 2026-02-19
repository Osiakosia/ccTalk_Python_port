\
from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Optional, List

import serial

from .crc import validate_crc8, validate_crc16_like_csharp
from .dispatcher import Packet, Dispatcher

log = logging.getLogger("cctalk")

@dataclass
class ParserState:
    previous_dst: int = 0
    previous_header: int = 0

class CcTalkParser:
    """
    Parses ccTalk frames from a byte buffer.

    Frame format (as assumed in your C#):
        dst, size, (crc16_lsb OR src), header, data[size], checksum_byte
    Your CRC16 mode uses: received CRC = message[2] (LSB) + message[last] (MSB)
    and calculates over [dst, size, header] + data.
    """
    def __init__(self) -> None:
        self.state = ParserState()

    def _uses_crc16(self, dst: int) -> bool:
        # Mirrors: dst == 0x28 || previousDst == 0x28
        return dst == 0x28 or self.state.previous_dst == 0x28

    def feed(self, buf: bytearray) -> List[Packet]:
        packets: List[Packet] = []

        # Try to parse as many frames as possible
        while len(buf) >= 5:
            dst = buf[0]
            size = buf[1]

            if size > 250:
                log.warning("Unusual size byte: %d, discarding 1 byte to re-sync.", size)
                del buf[0:1]
                continue

            uses_crc16 = self._uses_crc16(dst)
            full_len = 5 + size  # same in your C# for both modes
            if len(buf) < full_len:
                break

            raw = bytes(buf[:full_len])
            header = raw[3]
            data = raw[4:4 + size]

            # Derive src using your approach
            src = self.state.previous_dst if dst == 0x01 else 0x01

            # Validate checksum
            if uses_crc16:
                ok = validate_crc16_like_csharp(raw)
                if not ok:
                    log.debug("CRC16 mismatch (dst=0x%02X prev=0x%02X) – resync by 1 byte.", dst, self.state.previous_dst)
                    del buf[0:1]
                    continue
            else:
                ok = validate_crc8(raw)
                if not ok:
                    log.debug("CRC8 mismatch (dst=0x%02X) – resync by 1 byte.", dst)
                    del buf[0:1]
                    continue

            # Determine handler header exactly like your C#:
            # if dst == 0x01 (message to Master), use previous_header (the request header)
            # else use current header.
            handler_header = self.state.previous_header if dst == 0x01 else header

            pkt = Packet(
                handler_header=handler_header,
                dst=dst,
                src=src,
                header=header,
                data=data,
                raw=raw,
                uses_crc16=uses_crc16
            )
            packets.append(pkt)

            # Update state like C#
            self.state.previous_dst = dst
            self.state.previous_header = header

            del buf[:full_len]

        return packets

class SerialReader:
    BYTE_TIMEOUT_MS = 50

    def __init__(self, port: str, baudrate: int = 9600) -> None:
        self.port = port
        self.baudrate = baudrate
        self._ser: Optional[serial.Serial] = None
        self._buf = bytearray()
        self._parser = CcTalkParser()
        self._last_byte_time: float = 0.0

    def open(self) -> None:
        self._ser = serial.Serial(
            self.port,
            self.baudrate,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=0.1,
            write_timeout=0.5,
            dsrdtr=False,
        )
        self._ser.dtr = True
        log.info("Opened serial port %s @ %d", self.port, self.baudrate)

    def close(self) -> None:
        if self._ser and self._ser.is_open:
            self._ser.close()
            log.info("Closed serial port")

    def read_and_parse(self) -> List[Packet]:
        if not self._ser:
            raise RuntimeError("Serial port not open")

        n = self._ser.in_waiting
        if n <= 0:
            return []

        chunk = self._ser.read(n)
        now = time.time()
        if self._last_byte_time and (now - self._last_byte_time) * 1000.0 > self.BYTE_TIMEOUT_MS:
            log.debug("Inter-byte gap > %dms (%0.1fms)", self.BYTE_TIMEOUT_MS, (now - self._last_byte_time) * 1000.0)

        self._last_byte_time = now
        self._buf.extend(chunk)
        return self._parser.feed(self._buf)

def run_forever(port: str, baudrate: int, dispatcher: Dispatcher) -> None:
    reader = SerialReader(port=port, baudrate=baudrate)
    reader.open()
    try:
        while True:
            pkts = reader.read_and_parse()
            if not pkts:
                time.sleep(0.01)
                continue                dispatcher.dispatch(pkt)

    except KeyboardInterrupt:
        pass
    finally:
        reader.close()
