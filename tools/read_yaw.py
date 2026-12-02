#!/usr/bin/env python3
"""ESP32 BNO08xのCSVヨー出力を読むシリアルモニター。

実行例:
    python3 -m pip install pyserial
    python3 tools/read_yaw.py --port /dev/ttyUSB0 --baudrate 115200
    python3 tools/read_yaw.py --port /dev/ttyACM0
"""

import argparse
import csv
import io
import math
import sys

import serial


EXPECTED_COLUMNS = (
    "timestamp_ms",
    "yaw_deg",
    "yaw_unwrapped_deg",
    "pitch_deg",
    "roll_deg",
    "status",
)


def parse_arguments():
    parser = argparse.ArgumentParser(
        description="ESP32 BNO08xのヨー角CSVをシリアルから表示します。"
    )
    parser.add_argument(
        "--port",
        default="/dev/ttyUSB0",
        help="シリアルポート (既定: /dev/ttyUSB0; 例: /dev/ttyACM0)",
    )
    parser.add_argument(
        "--baudrate",
        type=int,
        default=115200,
        help="通信速度 (既定: 115200)",
    )
    return parser.parse_args()


def print_data_row(row, column_indexes):
    try:
        values = {name: row[index].strip() for name, index in column_indexes.items()}
        timestamp = int(values["timestamp_ms"])
        yaw = float(values["yaw_deg"])
        yaw_unwrapped = float(values["yaw_unwrapped_deg"])
        pitch = float(values["pitch_deg"])
        roll = float(values["roll_deg"])
        status = int(values["status"])
        if not all(
            math.isfinite(value) for value in (yaw, yaw_unwrapped, pitch, roll)
        ):
            raise ValueError("角度に有限でない値が含まれています")
    except (IndexError, ValueError, KeyError) as error:
        print(f"# 不正なCSV行を無視しました: {error}: {row}", flush=True)
        return

    print(
        f"{timestamp:>10} ms  "
        f"yaw={yaw:8.2f} deg  "
        f"unwrapped={yaw_unwrapped:9.2f} deg  "
        f"pitch={pitch:8.2f} deg  "
        f"roll={roll:8.2f} deg  "
        f"status={status}",
        flush=True,
    )


def main():
    args = parse_arguments()
    column_indexes = None

    try:
        with serial.Serial(args.port, args.baudrate, timeout=1) as port:
            print(
                f"# {args.port} を {args.baudrate} baud で読み取り中です "
                "(終了: Ctrl+C)",
                flush=True,
            )
            while True:
                raw_line = port.readline()
                if not raw_line:
                    continue

                line = raw_line.decode("utf-8", errors="replace").strip()
                if not line:
                    continue
                if line.startswith("#"):
                    print(line, flush=True)
                    continue

                try:
                    row = next(csv.reader(io.StringIO(line), strict=True))
                except (csv.Error, StopIteration) as error:
                    print(f"# CSV行を読み取れません: {error}: {line}", flush=True)
                    continue

                normalized = tuple(cell.strip() for cell in row)
                if normalized == EXPECTED_COLUMNS:
                    column_indexes = {
                        column: normalized.index(column) for column in EXPECTED_COLUMNS
                    }
                    print("# CSVヘッダーを認識しました", flush=True)
                    continue
                if column_indexes is None:
                    if len(row) == len(EXPECTED_COLUMNS):
                        column_indexes = {
                            column: index
                            for index, column in enumerate(EXPECTED_COLUMNS)
                        }
                        print(
                            "# ヘッダー未受信のため既定の列順で読み取りを開始します",
                            flush=True,
                        )
                    else:
                        print(f"# ヘッダー前の行を無視しました: {line}", flush=True)
                        continue

                print_data_row(row, column_indexes)
    except KeyboardInterrupt:
        print("\n# Ctrl+Cを受信しました。終了します。", flush=True)
        return 0
    except (serial.SerialException, OSError) as error:
        print(f"# シリアルポートエラー ({args.port}): {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
