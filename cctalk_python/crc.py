\
"""
Checksums ported from Program.cs
- CRC8 here means ccTalk additive checksum: sum(all bytes including checksum) % 256 == 0
- CRC16 is CCITT (poly 0x1021, init 0x0000) as used in your C#.
"""
from __future__ import annotations

def validate_crc8(message: bytes) -> bool:
    return (sum(message) & 0xFF) == 0

def calculate_crc8(data_without_checksum: bytes) -> int:
    s = sum(data_without_checksum) & 0xFF
    return (-s) & 0xFF  # same as (256 - (s % 256)) % 256

def crc16_ccitt(data: bytes, poly: int = 0x1021, init: int = 0x0000) -> int:
    crc = init & 0xFFFF
    for b in data:
        crc ^= (b << 8) & 0xFFFF
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ poly) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc & 0xFFFF

def validate_crc16_like_csharp(message: bytes) -> bool:
    """
    Mirrors ValidateCrc16Checksum(byte[] message):
    received CRC bytes: message[2] (LSB) and message[last] (MSB)
    calculated over: [dst, size, header] + data (data length = size)
    """
    if len(message) < 5:
        return False
    received = message[2] | (message[-1] << 8)

    dst = message[0]
    size = message[1]
    header = message[3]
    data = message[4:4 + size]
    data_to_check = bytes([dst, size, header]) + data
    return received == crc16_ccitt(data_to_check)
