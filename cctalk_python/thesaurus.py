"""
Auto-ported from thesaurus.cs
"""
from __future__ import annotations

from enum import IntEnum
from typing import Dict, Tuple


DEVICE_NAMES: Dict[int, str] = {
    "1": "Master",
    "2": "Coin Acceptor",
    "3": "Coin Dispenser",
    "4": "Note Acceptor",
    "5": "Note Dispenser",
    "10": "Unknown",
    "40": "iPRO/Recycler",
    "50": "Unknown",
    "80": "Unknown",
    "130": "Unknown",
    "131": "Unknown",
    "160": "Unknown",
    "195": "Unknown",
    "240": "Unknown"
}

HEADERS: Dict[int, str] = {
    "0": "Response Message",
    "1": "Reset device",
    "2": "Request comms status variables",
    "3": "Clear comms status variables",
    "4": "Request comms revision",
    "20": "Modify recycle current count setting",
    "21": "Clear total count",
    "22": "Pump RNG",
    "23": "Request cipher key",
    "24": "Request variable setting",
    "25": "Request variable key setting",
    "26": "Request total count",
    "27": "Enable Recycler",
    "28": "Dispense bills",
    "29": "Request recycler status",
    "30": "Emergency stop",
    "31": "Request store to cash box",
    "32": "Modify recycle currency setting",
    "33": "Request recycler software version",
    "34": "Request recycle count",
    "35": "Modify recycle count",
    "36": "Request recycle current count",
    "52": "Request Recycle Operating Mode",
    "53": "Modify Recycle Operating Mode",
    "54": "Request Stack Box Information",
    "59": "Recycle Read buffered Bill events",
    "129": "Read barcode data",
    "136": "Store encryption code",
    "137": "Switch encryption code",
    "138": "Finish firmware upgrade",
    "139": "Begin firmware upgrade",
    "140": "Upload firmware",
    "141": "Request firmware upgrade capability",
    "145": "Request currency revision",
    "152": "Request bill operating mode",
    "153": "Modify bill operating mode",
    "154": "Route bill",
    "155": "Request bill position",
    "156": "Request country scaling factor",
    "157": "Request bill id",
    "159": "Read buffered bill events",
    "163": "Test hopper",
    "164": "Enable hopper",
    "165": "Modify Variable Set",
    "166": "Request hopper status",
    "167": "Dispense hopper coins",
    "170": "Request base year",
    "172": "Emergency stop",
    "178": "Request bank select",
    "179": "Modify bank select",
    "192": "Request build code",
    "195": "Request last modification date",
    "196": "Request creation date",
    "197": "Calculate ROM checksum",
    "210": "Modify sorter paths",
    "213": "Request Option flags",
    "216": "Request data storage availability",
    "217": "Request payout high / low status",
    "227": "Request master inhibit status",
    "228": "Modify master inhibit status",
    "229": "Read buffered credit or error codes",
    "230": "Request inhibit status",
    "231": "Modify inhibit status",
    "241": "Request software revision",
    "242": "Request serial number",
    "243": "Request database version",
    "244": "Request product code",
    "245": "Request equipment category id",
    "246": "Request manufacturer id",
    "247": "Request variable set",
    "249": "Request polling priority",
    "250": "Address Random",
    "251": "Address Change",
    "252": "Address Clash",
    "253": "Address Poll",
    "254": "Simple poll",
    "255": "Factory set-up and test"
}

class BillDenomination(IntEnum):
    Euro5 = 1
    Euro10 = 2
    Euro20 = 3
    Euro50 = 4
    Euro100 = 5
    Euro200 = 6
    Euro500 = 7

BILL_EVENTS: Dict[Tuple[int, int], str] = {
    "0,0": "Master inhibit active",
    "0,1": "Bill returned from escrow",
    "0,2": "Invalid bill (validation fail)",
    "0,3": "Invalid bill (transport problem)",
    "0,4": "Inhibited bill (on serial)",
    "0,5": "Inhibited bill (on DIP switches)",
    "0,6": "Bill jammed in transport (unsafe mode)",
    "0,7": "Bill jammed in stacker",
    "0,8": "Bill pulled backwards",
    "0,9": "Bill tamper",
    "0,10": "Stacker OK",
    "0,11": "Stacker removed",
    "0,12": "Stacker inserted",
    "0,13": "Stacker faulty",
    "0,14": "Stacker full",
    "0,15": "Stacker jammed",
    "0,16": "Bill jammed in transport (safe mode)",
    "0,17": "Opto fraud detected",
    "0,18": "String fraud detected",
    "0,19": "Anti-string mechanism faulty",
    "0,20": "Barcode detected",
    "0,21": "Unknown bill type stacked"
}
# BILL_EVENTS keys are stored as "a,b" strings to keep JSON pretty; convert helper below.

def bill_event_description(result_a: int, result_b: int) -> str:
    return BILL_EVENTS.get(f"{result_a},{result_b}", "Unknown/Unmapped bill event")


COIN_ACCEPTOR_ERRORS: Dict[int, Dict[str, str]] = {
    "0": {
        "description": "Null event (no error)",
        "rejected": "No"
    },
    "1": {
        "description": "Reject coin",
        "rejected": "Yes"
    },
    "2": {
        "description": "Inhibited coin",
        "rejected": "Yes"
    },
    "3": {
        "description": "Multiple window",
        "rejected": "Yes"
    },
    "4": {
        "description": "Wake-up timeout",
        "rejected": "Possible"
    },
    "5": {
        "description": "Validation timeout",
        "rejected": "Possible"
    },
    "6": {
        "description": "Credit sensor timeout",
        "rejected": "Possible"
    },
    "7": {
        "description": "Sorter opto timeout",
        "rejected": "No"
    },
    "8": {
        "description": "2nd close coin error",
        "rejected": "Yes"
    },
    "9": {
        "description": "Accept gate not ready",
        "rejected": "Yes"
    },
    "10": {
        "description": "Credit sensor not ready",
        "rejected": "Yes"
    },
    "11": {
        "description": "Sorter not ready",
        "rejected": "Yes"
    },
    "12": {
        "description": "Reject coin not cleared",
        "rejected": "Yes"
    },
    "13": {
        "description": "Validation sensor not ready",
        "rejected": "Yes"
    },
    "14": {
        "description": "Credit sensor blocked",
        "rejected": "Yes"
    },
    "15": {
        "description": "Sorter opto blocked",
        "rejected": "Yes"
    },
    "16": {
        "description": "Credit sequence error",
        "rejected": "No"
    },
    "17": {
        "description": "Coin going backwards",
        "rejected": "No"
    },
    "18": {
        "description": "Coin too fast (credit sensor)",
        "rejected": "No"
    },
    "19": {
        "description": "Coin too slow (credit sensor)",
        "rejected": "No"
    },
    "20": {
        "description": "C.O.S. mechanism activated",
        "rejected": "No"
    },
    "21": {
        "description": "DCE opto timeout",
        "rejected": "Possible"
    },
    "22": {
        "description": "DCE opto not seen",
        "rejected": "Yes"
    },
    "23": {
        "description": "Credit sensor reached too early",
        "rejected": "No"
    },
    "24": {
        "description": "Reject coin (sequential trip)",
        "rejected": "Yes"
    },
    "25": {
        "description": "Reject slug",
        "rejected": "Yes"
    },
    "26": {
        "description": "Reject sensor blocked",
        "rejected": "No"
    },
    "27": {
        "description": "Games overload",
        "rejected": "No"
    },
    "28": {
        "description": "Max coin meter pulses exceeded",
        "rejected": "No"
    },
    "29": {
        "description": "Accept gate open not closed",
        "rejected": "No"
    },
    "30": {
        "description": "Accept gate closed not open",
        "rejected": "Yes"
    },
    "31": {
        "description": "Manifold opto timeout",
        "rejected": "No"
    },
    "32": {
        "description": "Manifold opto blocked",
        "rejected": "Yes"
    },
    "33": {
        "description": "Manifold not ready",
        "rejected": "Yes"
    },
    "34": {
        "description": "Security status changed",
        "rejected": "Possible"
    },
    "35": {
        "description": "Motor exception",
        "rejected": "Possible"
    },
    "36": {
        "description": "Swallowed coin",
        "rejected": "No"
    },
    "37": {
        "description": "Coin too fast (validation sensor)",
        "rejected": "Yes"
    },
    "38": {
        "description": "Coin too slow (validation sensor)",
        "rejected": "Yes"
    },
    "39": {
        "description": "Coin incorrectly sorted",
        "rejected": "No"
    },
    "40": {
        "description": "External light attack",
        "rejected": "No"
    },
    "253": {
        "description": "Data block request",
        "rejected": "No"
    },
    "254": {
        "description": "Coin return mechanism activated",
        "rejected": "No"
    },
    "255": {
        "description": "Unspecified alarm code",
        "rejected": "No"
    }
}

def coin_acceptor_error_description(code: int) -> tuple[str, str]:
    info = COIN_ACCEPTOR_ERRORS.get(int(code))
    if not info:
        return ("Unknown error", "Unknown")
    return (info["description"], info["rejected"])
