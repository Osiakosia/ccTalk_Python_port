# ccTalk Python Port

Ported from your C# project (`Program.cs`, `CCTalkHandler.cs`, `thesaurus.cs`).

## Install
```bash
pip install -r requirements.txt
```

## Run
```bash
python -m cctalk_python.main --port COM5 --baud 9600 --log INFO
```

(Use `--log DEBUG` for checksum resync diagnostics.)

## Notes
- CRC8: additive checksum (sum of all bytes including checksum == 0 mod 256)
- CRC16: CCITT poly 0x1021 init 0x0000, validated like your C# for device 0x28 (iPRO/Recycler)
