#!/usr/bin/env python3
"""Basic, read-only metadata inspection for firmware files.

This script does not emulate, execute, modify, or certify firmware.
"""
from __future__ import annotations

import argparse
import hashlib
import math
from pathlib import Path


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def shannon_entropy(path: Path) -> float:
    counts = [0] * 256
    total = 0
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            total += len(chunk)
            for byte in chunk:
                counts[byte] += 1
    if total == 0:
        return 0.0
    entropy = 0.0
    for count in counts:
        if count:
            probability = count / total
            entropy -= probability * math.log2(probability)
    return entropy


def printable_strings(path: Path, min_length: int = 4) -> list[str]:
    results: list[str] = []
    current = bytearray()
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            for byte in chunk:
                if 32 <= byte <= 126:
                    current.append(byte)
                else:
                    if len(current) >= min_length:
                        results.append(current.decode("ascii", errors="replace"))
                    current.clear()
    if len(current) >= min_length:
        results.append(current.decode("ascii", errors="replace"))
    return results


def inspect(path: Path, show_strings: bool, limit: int) -> None:
    if not path.is_file():
        print(f"[!] Not a file: {path}")
        return

    print(f"\n=== {path} ===")
    print(f"Size:     {path.stat().st_size} bytes")
    print(f"SHA-256:  {sha256_file(path)}")
    print(f"Entropy:  {shannon_entropy(path):.4f} bits/byte (0 to 8)")

    if show_strings:
        strings = printable_strings(path)
        print(f"Printable ASCII strings (minimum length 4): {len(strings)}")
        for item in strings[:limit]:
            print(f"  {item}")
        if len(strings) > limit:
            print(f"  ... {len(strings) - limit} more omitted")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Read-only metadata and printable-string inspection."
    )
    parser.add_argument("files", nargs="+", type=Path, help="Firmware files to inspect")
    parser.add_argument(
        "--strings", action="store_true",
        help="print printable ASCII strings (review output for secrets)"
    )
    parser.add_argument(
        "--limit", type=int, default=80,
        help="maximum strings to display per file (default: 80)"
    )
    args = parser.parse_args()

    if args.limit < 0:
        parser.error("--limit must be zero or greater")

    for path in args.files:
        inspect(path, args.strings, args.limit)


if __name__ == "__main__":
    main()
