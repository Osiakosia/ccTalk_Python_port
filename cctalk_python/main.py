\
from __future__ import annotations

import argparse
import logging

from cctalk.dispatcher import Dispatcher
from cctalk.handlers import register_all
from cctalk.serial_reader import run_forever

def main() -> None:
    ap = argparse.ArgumentParser(description="ccTalk RS232 sniffer/decoder (ported from C#)")
    ap.add_argument("--port", default="COM5", help="Serial port (e.g., COM5 or /dev/ttyUSB0)")
    ap.add_argument("--baud", default=9600, type=int, help="Baudrate (default 9600)")
    ap.add_argument("--log", default="INFO", help="Log level: DEBUG/INFO/WARNING/ERROR")
    args = ap.parse_args()

    logging.basicConfig(
        level=getattr(logging, args.log.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(message)s",
    )

    dispatcher = Dispatcher()
    register_all(dispatcher)

    run_forever(port=args.port, baudrate=args.baud, dispatcher=dispatcher)

if __name__ == "__main__":
    main()
