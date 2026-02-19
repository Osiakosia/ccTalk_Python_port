\
from __future__ import annotations

import logging
from typing import List

from .dispatcher import Packet, Dispatcher
from .thesaurus import (
    BillDenomination,
    bill_event_description,
    coin_acceptor_error_description,
)

log = logging.getLogger("cctalk")

def _b2hex(b: bytes) -> str:
    return b.hex("-").upper() if b else ""

def _u16_le(lo: int, hi: int) -> int:
    return (lo & 0xFF) | ((hi & 0xFF) << 8)

def _u32_le(b0: int, b1: int, b2: int, b3: int) -> int:
    return (b0 & 0xFF) | ((b1 & 0xFF) << 8) | ((b2 & 0xFF) << 16) | ((b3 & 0xFF) << 24)

def _event_type(result_a: int, result_b: int) -> str:
    # Port of GetEventType in your C#
    if result_a == 0:
        return "Error"
    if result_b in (0, 1):
        return "Bill"
    return "Credit"

# ---- Handlers (ported) ----

def handle_response(pkt: Packet) -> None:
    # 0x00
    if pkt.is_request:
        log.info("  Request -> Response Message (?)")
    else:
        log.info("  Response -> %s", "ACK" if len(pkt.data) == 0 else _b2hex(pkt.data))

def handle_reset(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Reset device")
        return
    log.info("  Response -> Reset device")
    if len(pkt.data) == 0:
        if pkt.header == 0x00:
            log.info("    ACK – Device will reset now")
        elif pkt.header == 0x05:
            log.info("    NAK – Reset command was rejected")
        else:
            log.info("    Unknown empty response with header 0x%02X", pkt.header)
    else:
        log.info("    Unexpected data: %s", _b2hex(pkt.data))

def handle_nak(pkt: Packet) -> None:
    log.info("  NAK received")

def handle_modify_recycle_current_count(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Modify recycle current count setting")
        if len(pkt.data) == 3:
            unit, denom, count = pkt.data
            log.info("    Unit: %d | Denomination: %d | Count: %d", unit, denom, count)
        elif len(pkt.data) == 5:
            unit = pkt.data[0]
            denom = _u16_le(pkt.data[1], pkt.data[2])
            count = _u16_le(pkt.data[3], pkt.data[4])
            log.info("    Unit: %d | Denomination: %d | Count: %d", unit, denom, count)
        else:
            log.info("    Raw: %s", _b2hex(pkt.data))
        return
    log.info("  Response -> Modify recycle current count setting | %s", _b2hex(pkt.data))

def handle_clear_total_count(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Clear total count")
        return
    log.info("  Response -> Clear total count | %s", _b2hex(pkt.data))

def handle_pump_rng(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Pump RNG")
        return
    log.info("  Response -> Pump RNG | %s", _b2hex(pkt.data))

def handle_request_cipher_key(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Request cipher key")
        return
    log.info("  Response -> Request cipher key")
    if len(pkt.data) >= 1:
        log.info("    Key: %s", _b2hex(pkt.data))

def handle_request_variable_set(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Request variable setting")
        if len(pkt.data) == 2:
            log.info("    Var Set: %d | Index: %d", pkt.data[0], pkt.data[1])
        else:
            log.info("    Raw: %s", _b2hex(pkt.data))
        return
    log.info("  Response -> Request variable setting | %s", _b2hex(pkt.data))

def handle_modify_variable_key_set(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Request variable key setting")
        log.info("    Data: %s", _b2hex(pkt.data))
        return
    log.info("  Response -> Request variable key setting | %s", _b2hex(pkt.data))

def handle_request_total_count(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Request total count")
        log.info("    Data: %s", _b2hex(pkt.data))
        return
    log.info("  Response -> Request total count")
    log.info("    Data: %s", _b2hex(pkt.data))

def handle_enable_recycle(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Enable Recycler")
        if len(pkt.data) == 2:
            unit, enable = pkt.data
            log.info("    Unit: %d | Enable: %s", unit, "Yes" if enable else "No")
        else:
            log.info("    Raw: %s", _b2hex(pkt.data))
        return
    log.info("  Response -> Enable Recycler | %s", _b2hex(pkt.data))

def handle_dispense_bill(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Dispense bills")
        log.info("    Data: %s", _b2hex(pkt.data))
        return
    log.info("  Response -> Dispense bills | %s", _b2hex(pkt.data))

def handle_request_recycle_status(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Request recycler status")
        return
    log.info("  Response -> Request recycler status")
    if len(pkt.data) >= 1:
        log.info("    Status bytes: %s", _b2hex(pkt.data))

def handle_emergency_stop(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Emergency stop")
        return
    log.info("  Response -> Emergency stop | %s", _b2hex(pkt.data))

def handle_store_to_cash_box(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Store to Cash Box")
        if len(pkt.data) == 1:
            log.info("    Recycler Unit: %d", pkt.data[0])
        elif len(pkt.data) == 2:
            log.info("    Recycler Unit: %d | Recycle Box No.: %d", pkt.data[0], pkt.data[1])
        else:
            log.info("    Unexpected data length: %d | %s", len(pkt.data), _b2hex(pkt.data))
        return

    log.info("  Response -> Store to Cash Box")
    if len(pkt.data) == 1:
        log.info("    Event Counter: %d", pkt.data[0])
    else:
        log.info("    Unexpected response data: %s", _b2hex(pkt.data))

def handle_modify_recycle_currency_setting(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Modify recycle currency setting")
        log.info("    Data: %s", _b2hex(pkt.data))
        return
    log.info("  Response -> Modify recycle currency setting | %s", _b2hex(pkt.data))

def handle_request_recycler_software_version(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Request recycler software version")
        return
    log.info("  Response -> Request recycler software version")
    if pkt.data:
        try:
            s = pkt.data.decode(errors="ignore").strip("\x00")
            log.info("    Version: %s", s)
        except Exception:
            log.info("    Raw: %s", _b2hex(pkt.data))

def handle_request_recycle_count(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Request recycle count")
        log.info("    Data: %s", _b2hex(pkt.data))
        return
    log.info("  Response -> Request recycle count | %s", _b2hex(pkt.data))

def handle_modify_recycle_count(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Modify recycle count")
        d = pkt.data
        if len(d) == 2:
            unit, count = d
            if count == 0:
                log.info("    Unit #%d: set to 'fill to full'", unit)
            else:
                log.info("    Unit #%d: max notes – %d", unit, count)
        elif len(d) == 4:
            sel = d[0]
            max_notes = _u16_le(d[1], d[2])
            recycler_no = d[3]
            log.info("    Recycler Unit Selector: %d", sel)
            if max_notes == 0:
                log.info("    Recycler #%d: set to 'fill to full'", recycler_no)
            else:
                log.info("    Recycler #%d: max notes – %d", recycler_no, max_notes)
        else:
            log.info("    Unrecognized format (%d bytes): %s", len(d), _b2hex(d))
        return
    log.info("  Response -> Modify recycle count | %s", _b2hex(pkt.data))

def handle_request_recycle_current_count(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Request recycle current count")
        log.info("    Data: %s", _b2hex(pkt.data))
        return
    log.info("  Response -> Request recycle current count | %s", _b2hex(pkt.data))

def handle_request_recycle_operating_mode(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Request Recycle Operating Mode")
        return
    log.info("  Response -> Request Recycle Operating Mode | %s", _b2hex(pkt.data))

def handle_modify_recycle_operating_mode(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Modify Recycle Operating Mode")
        log.info("    Data: %s", _b2hex(pkt.data))
        return
    log.info("  Response -> Modify Recycle Operating Mode | %s", _b2hex(pkt.data))

def handle_request_stack_box_information(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Request Stack Box Information")
        return
    log.info("  Response -> Request Stack Box Information | %s", _b2hex(pkt.data))

def handle_recycle_read_buffered_bill_events(pkt: Packet) -> None:
    # header 0x3B in your C# is "Recycle Read buffered Bill events"
    if pkt.is_request:
        log.info("  Request -> Recycle Read buffered Bill events")
        return
    log.info("  Response -> Recycle Read buffered Bill events")
    _handle_bill_events_payload(pkt.data)

def handle_request_currency_revision(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Request currency revision")
        return
    log.info("  Response -> Request currency revision | %s", _b2hex(pkt.data))

def handle_read_buffered_bill_events(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Read buffered bill events")
        return
    log.info("  Response -> Read buffered bill events")
    _handle_bill_events_payload(pkt.data)

def _handle_bill_events_payload(data: bytes) -> None:
    if len(data) < 1:
        log.info("    Data too short to contain event index.")
        return
    latest = data[0]
    log.info("    Last Bill Events index: %d", latest)

    max_events = min((len(data) - 1) // 2, 5)
    for i in range(max_events):
        offset = 1 + i * 2
        if offset + 1 >= len(data):
            break
        a = data[offset]
        b = data[offset + 1]
        denom = "-"
        if b in (0, 1):
            try:
                denom = BillDenomination(a).name
            except Exception:
                denom = "-"
        desc = bill_event_description(a, b)
        event_type = _event_type(a, b)
        event_index = (latest - i) & 0xFF
        log.info("    [%02X] %s | A=%d B=%d | denom=%s | %s", event_index, event_type, a, b, denom, desc)

def handle_test_hopper(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Test hopper")
        log.info("    Data: %s", _b2hex(pkt.data))
        return
    log.info("  Response -> Test hopper | %s", _b2hex(pkt.data))

def handle_enable_hopper(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Enable hopper")
        if len(pkt.data) == 2:
            log.info("    Hopper No: %d | Enable: %s", pkt.data[0], "Yes" if pkt.data[1] else "No")
        else:
            log.info("    Raw: %s", _b2hex(pkt.data))
        return
    log.info("  Response -> Enable hopper | %s", _b2hex(pkt.data))

def handle_modify_variable_set(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Modify Variable Set")
        log.info("    Data: %s", _b2hex(pkt.data))
        return
    log.info("  Response -> Modify Variable Set | %s", _b2hex(pkt.data))

def handle_request_hopper_status(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Request hopper status")
        if len(pkt.data) == 1:
            log.info("    Hopper No: %d", pkt.data[0])
        return

    log.info("  Response -> Request hopper status")
    if len(pkt.data) >= 2:
        status = pkt.data[0]
        event = pkt.data[1]
        log.info("    Status: 0x%02X | Event: 0x%02X | raw=%s", status, event, _b2hex(pkt.data))

def handle_dispense_hopper_coins(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Dispense hopper coins")
        if len(pkt.data) == 3:
            hopper, count_lo, count_hi = pkt.data
            log.info("    Hopper: %d | Count: %d", hopper, _u16_le(count_lo, count_hi))
        else:
            log.info("    Raw: %s", _b2hex(pkt.data))
        return
    log.info("  Response -> Dispense hopper coins | %s", _b2hex(pkt.data))

def handle_modify_master_inhibit_status(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Modify master inhibit status")
        if len(pkt.data) == 1:
            log.info("    Master inhibit: %s", "Enabled" if pkt.data[0] else "Disabled")
        else:
            log.info("    Raw: %s", _b2hex(pkt.data))
        return
    log.info("  Response -> Modify master inhibit status | %s", _b2hex(pkt.data))

def handle_read_buffered_credit(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Read buffered credit/error codes")
        return

    log.info("  Response -> Read buffered credit/error codes")
    data = pkt.data
    if len(data) < 1:
        log.info("    Data too short to contain event counter.")
        return

    event_counter = data[0]
    log.info("    Event Counter: %d", event_counter)

    event_count = min((len(data) - 1) // 2, 5)
    for i in range(event_count):
        offset = 1 + i * 2
        if offset + 1 >= len(data):
            log.info("    Skipping incomplete event at offset %d", offset)
            break
        result_a = data[offset]
        result_b = data[offset + 1]
        if result_a == 0:
            desc, rejected = coin_acceptor_error_description(result_b)
            log.info("    [%d] Error code: 0x%02X – %s (Rejected: %s)", i + 1, result_b, desc, rejected)
        else:
            if result_b == 0:
                sorter = "No sorter"
            elif 1 <= result_b <= 8:
                sorter = f"Sorter path {result_b}"
            else:
                sorter = f"Unknown sorter path ({result_b})"
            log.info("    [%d] Coin accepted – ID: %d, %s", i + 1, result_a, sorter)

def handle_modify_inhibit_status(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Modify Inhibit Status")
        for i, mask in enumerate(pkt.data):
            for bit in range(8):
                bill_id = i * 8 + bit + 1
                enabled = (mask & (1 << bit)) != 0
                log.info("    Coin/Bill %d: %s", bill_id, "Enabled" if enabled else "Inhibited")
        return

    log.info("  Response -> Modify Inhibit Status")
    if len(pkt.data) == 0:
        if pkt.header == 0x00:
            log.info("    ACK – Inhibit mask accepted.")
        elif pkt.header == 0x05:
            log.info("    NAK – Inhibit mask rejected.")
        else:
            log.info("    Unknown empty response with header 0x%02X", pkt.header)
    else:
        log.info("    Unexpected response data: %s", _b2hex(pkt.data))

def handle_modify_sorter_paths(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Modify Sorter Paths")
        d = pkt.data
        if len(d) == 2:
            log.info("    Coin Position: %d | Sorter Path: %d", d[0], d[1])
        elif len(d) >= 2:
            log.info("    Coin Position: %d", d[0])
            for i in range(1, len(d)):
                log.info("    Override Path %d: %d", i, d[i])
        else:
            log.info("    Invalid request format: %s", _b2hex(d))
        return

    log.info("  Response -> Modify Sorter Paths")
    if len(pkt.data) == 0:
        if pkt.header == 0x00:
            log.info("    ACK – Sorter paths modified.")
        elif pkt.header == 0x05:
            log.info("    NAK – Command rejected.")
        else:
            log.info("    Unknown empty response with header 0x%02X", pkt.header)
    else:
        log.info("    Unexpected response data: %s", _b2hex(pkt.data))

def handle_request_payout_high_low_status(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Payout High/Low Status")
        if len(pkt.data) == 1:
            log.info("    Hopper No: %d", pkt.data[0])
        elif len(pkt.data) == 0:
            log.info("    No hopper specified (Format A)")
        else:
            log.info("    Unexpected request length: %d", len(pkt.data))
        return

    log.info("  Response -> Payout High/Low Status")
    if len(pkt.data) != 1:
        log.info("    Invalid response length: %d, expected 1 byte | raw=%s", len(pkt.data), _b2hex(pkt.data))
        return
    status = pkt.data[0]
    low_active = (status & 0b0000_0001) != 0
    high_active = (status & 0b0000_0010) != 0
    low_supported = (status & 0b0001_0000) != 0
    high_supported = (status & 0b0010_0000) != 0
    log.info("    Low Level Sensor:  %s", ("LOW" if low_active else "OK") if low_supported else "Not Supported")
    log.info("    High Level Sensor: %s", ("FULL" if high_active else "OK") if high_supported else "Not Supported")

def handle_simple_poll(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Simple poll")
        return
    log.info("  Response -> Simple poll | %s", _b2hex(pkt.data))

def handle_factory_setup_and_test(pkt: Packet) -> None:
    if pkt.is_request:
        log.info("  Request -> Factory setup and test")
        log.info("    Data: %s", _b2hex(pkt.data))
        return
    log.info("  Response -> Factory setup and test | %s", _b2hex(pkt.data))

# ---- Registration ----

def register_all(dispatcher: Dispatcher) -> None:
    dispatcher.register(0x00, handle_response)
    dispatcher.register(0x01, handle_reset)
    dispatcher.register(0x05, handle_nak)
    dispatcher.register(0x14, handle_modify_recycle_current_count)
    dispatcher.register(0x15, handle_clear_total_count)
    dispatcher.register(0x16, handle_pump_rng)
    dispatcher.register(0x17, handle_request_cipher_key)
    dispatcher.register(0x18, handle_request_variable_set)
    dispatcher.register(0x19, handle_modify_variable_key_set)
    dispatcher.register(0x1A, handle_request_total_count)
    dispatcher.register(0x1B, handle_enable_recycle)
    dispatcher.register(0x1C, handle_dispense_bill)
    dispatcher.register(0x1D, handle_request_recycle_status)
    dispatcher.register(0x1E, handle_emergency_stop)
    dispatcher.register(0x1F, handle_store_to_cash_box)
    dispatcher.register(0x20, handle_modify_recycle_currency_setting)
    dispatcher.register(0x21, handle_request_recycler_software_version)
    dispatcher.register(0x22, handle_request_recycle_count)
    dispatcher.register(0x23, handle_modify_recycle_count)
    dispatcher.register(0x24, handle_request_recycle_current_count)
    dispatcher.register(0x34, handle_request_recycle_operating_mode)
    dispatcher.register(0x35, handle_modify_recycle_operating_mode)
    dispatcher.register(0x36, handle_request_stack_box_information)
    dispatcher.register(0x3B, handle_recycle_read_buffered_bill_events)
    dispatcher.register(0x91, handle_request_currency_revision)
    dispatcher.register(0x9F, handle_read_buffered_bill_events)
    dispatcher.register(0xA3, handle_test_hopper)
    dispatcher.register(0xA4, handle_enable_hopper)
    dispatcher.register(0xA5, handle_modify_variable_set)
    dispatcher.register(0xA6, handle_request_hopper_status)
    dispatcher.register(0xA7, handle_dispense_hopper_coins)
    dispatcher.register(0xD2, handle_modify_sorter_paths)
    dispatcher.register(0xD9, handle_request_payout_high_low_status)
    dispatcher.register(0xE4, handle_modify_master_inhibit_status)
    dispatcher.register(0xE5, handle_read_buffered_credit)
    dispatcher.register(0xE7, handle_modify_inhibit_status)
    dispatcher.register(0xFE, handle_simple_poll)
    dispatcher.register(0xFF, handle_factory_setup_and_test)
