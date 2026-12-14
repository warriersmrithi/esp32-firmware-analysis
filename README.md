# ESP32 Firmware Extraction and Static Analysis

A practical firmware-analysis case study using an ESP32 smart-lock demonstration application. The project documents flash acquisition, partition identification, application-image extraction, printable-string inspection, image validation, and a limited Ghidra examination.

> **Scope:** This is an authorized lab demonstration using firmware created for the experiment. The PIN `4829` was intentionally embedded in the demo firmware. This repository does not claim to have compromised a commercial product or bypassed an authentication mechanism.

## Objectives

- Acquire a raw flash image from an ESP32 development board.
- Identify the flash partition layout and extract the application partition.
- Validate the extracted ESP32 image.
- Search the application image for readable strings.
- Inspect the hardcoded demonstration PIN in Ghidra and verify its bytes and offsets.
- Explain the security implications and limitations of plaintext credentials in firmware.

## Hardware and lab setup

| Item | Recorded details |
|---|---|
| Device | ESP32 development board |
| Chip identification | ESP32-D0WD-V3, revision 3.1 |
| Flash capacity | 4 MiB (4,194,304 bytes) |
| Host OS | Ubuntu Linux |
| Serial device | `/dev/ttyUSB0` |
| Acquisition interface | USB connection through the board's USB-to-UART bridge to the ESP32 ROM bootloader |
| Firmware | Author-created Smart Lock v1.0 demonstration firmware |
| Application behavior | Prompts for a PIN; displays `UNLOCKED` for the demo PIN and `DENIED` otherwise |

The USB method above applies to this development board. It must not be generalized to every embedded product. A USB connector may only expose charging or application-level communication. Depending on board design and access controls, hardware analysts may instead investigate exposed UART, JTAG, or SPI flash connections. These are alternative interfaces, not the method used for this particular extraction.

## Tools and recorded versions

| Tool | Recorded version / details |
|---|---|
| `esptool` | v5.6.0 was used in the earlier lab workflow; the later captured `image_info` output identifies `esptool.py v4.7.0` in the active shell. The environment/version differed between runs. |
| `esp32_image_parser.py` | Used with `show_partitions`; exact repository revision/version not recorded. |
| Python | Python 3; exact version not recorded. |
| `makeelf` | Python dependency required by the parser. |
| `esp32_firmware_reader` | Additional parser module dependency; it was missing in one environment, and its installation/source was not recorded. |
| GNU `strings` | Used with `-a -n 4`; exact binutils version not recorded. |
| `xxd` | Used to verify bytes at the PIN offset; exact version not recorded. |
| Ghidra | 12.1 |
| Ghidra language selection | Xtensa, little-endian, 32-bit; exact language identifier not recorded. |

Do not infer missing version numbers. If reproducing the work, record the exact output of each tool's version command in your own environment.

## Artifacts

| Artifact | Description | Included in this repository? |
|---|---|---|
| `dump.bin` | Complete 4 MiB flash dump | No |
| `app0.bin` | Extracted 1,310,720-byte application partition | No |
| Ghidra project | Local project used to inspect the application image | No |
| Screenshots | Terminal and Ghidra evidence | Not included; add reviewed screenshots yourself |

Raw firmware is excluded by default because dumps may contain credentials, personal data, device identifiers, or proprietary code. The `.gitignore` excludes common firmware binary extensions.

## Workflow and reproduction commands

Run these commands from the directory containing your local `dump.bin` and `app0.bin`. The binaries are intentionally not part of this repository.

### 1. Acquire flash

The lab board exposed the ESP32 ROM bootloader through its USB-to-UART bridge. The 4 MiB flash was read as four 1 MiB chunks:

```bash
esptool --chip esp32 --port /dev/ttyUSB0 --baud 115200 read_flash 0x000000 0x100000 part1.bin
esptool --chip esp32 --port /dev/ttyUSB0 --baud 115200 read_flash 0x100000 0x100000 part2.bin
esptool --chip esp32 --port /dev/ttyUSB0 --baud 115200 read_flash 0x200000 0x100000 part3.bin
esptool --chip esp32 --port /dev/ttyUSB0 --baud 115200 read_flash 0x300000 0x100000 part4.bin
cat part1.bin part2.bin part3.bin part4.bin > dump.bin
```

Expected combined size: `4,194,304` bytes.

> esptool command syntax varies by major version. The commands above reflect the recorded acquisition workflow. Check `esptool --help` for the syntax supported by your installed version.

### 2. Identify partitions

```bash
python3 esp32_image_parser.py show_partitions dump.bin
```

The parser was run locally. It requires its Python modules, including `makeelf` and `esp32_firmware_reader`; the latter was missing in one attempted environment. The parser version and exact dependency installation procedure were not retained in the lab notes.

### 3. Extract `app0`

```bash
dd if=dump.bin of=app0.bin bs=1 skip=$((0x10000)) count=$((0x140000)) status=progress
```

This copies `0x140000` bytes beginning at flash offset `0x10000`. Expected output size: `1,310,720` bytes (1.25 MiB).

### 4. Validate the ESP32 image

The captured validation command and output were:

```bash
esptool --chip esp32 image_info app0.bin
```

The recorded output identified `esptool.py v4.7.0`, file size `1,310,720` bytes, entry point `0x40081a78`, six segments, a valid checksum (`fa`), and a valid validation hash. See `analysis/partition-layout.md` for the segment details and validation record.

### 5. Inspect printable strings and verify the PIN bytes

```bash
strings -a -n 4 app0.bin | grep -E '4829|SMART LOCK|Enter PIN|UNLOCKED|DENIED'
xxd -s 0x89c5 -l 5 app0.bin
xxd -s 0x189c5 -l 5 dump.bin
```

The expected string output includes the smart-lock banner, PIN prompt, success/failure messages, and `4829`. The hex bytes at the application-relative offset are `34 38 32 39 00`, representing ASCII `4829` followed by a null terminator.

### 6. Run the included read-only helper

```bash
python3 scripts/firmware_info.py dump.bin app0.bin
python3 scripts/firmware_info.py --strings --limit 120 app0.bin
```

The helper reports file size, SHA-256, Shannon entropy, and printable ASCII strings. It does not execute firmware, detect malware, or certify that an image is safe.

## Confirmed findings

1. The full flash dump was 4 MiB (4,194,304 bytes).
2. The partition table placed `app0` at offset `0x10000`, with size `0x140000` (1,310,720 bytes).
3. `app0.bin` was extracted from that range of `dump.bin`.
4. The captured `image_info` output reported a six-segment ESP32 image with valid checksum and validation hash.
5. String extraction found `== SMART LOCK v1.0 ==`, `Enter PIN:`, `UNLOCKED`, `DENIED`, and `4829`.
6. The bytes at application-relative offset `0x89c5` were `34 38 32 39 00`.
7. Since `app0` begins at flash offset `0x10000`, the corresponding absolute flash offset is `0x189c5` (`0x10000 + 0x89c5`).
8. The demonstration PIN was intentionally placed in the lab firmware. This is a demonstration of a plaintext hardcoded-secret weakness, not evidence of a third-party product vulnerability.

## Limitations and responsible reporting

- The authentication function and its complete control flow/cross-references were not traced. Do not claim a full reverse engineering of the authentication routine.
- The analysis recovered a hardcoded demo PIN; it did not demonstrate an authentication bypass.
- The experiment did not establish that `app0` was the active boot slot at acquisition time.
- `app1` was reported as having invalid image magic in the earlier check; active-slot status was not inferred.
- Partition type/subtype numeric values were not preserved in the notes.
- Exact versions of several utilities and the partition parser revision were not recorded.
- The raw binaries and screenshots are not included. Add only screenshots you personally captured and reviewed for secrets and identifying data.

## Security recommendations

- Do not embed reusable passwords, PINs, API keys, or private keys as plaintext constants in application firmware.
- Use appropriate secure storage and per-device credentials; avoid shared fleet-wide secrets.
- Evaluate flash encryption and secure boot where supported, and configure/key-manage them correctly.
- Understand that secure boot authenticates firmware; it does not, by itself, encrypt stored firmware contents.
- Treat physical debug interfaces as part of the threat model and disable or restrict production debug access where appropriate.
- Authenticate firmware updates and protect the update process against unauthorized modification.

## Repository layout

```text
esp32-firmware-analysis/
├── README.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── scripts/
│   └── firmware_info.py
├── analysis/
│   ├── partition-layout.md
│   ├── strings-analysis.md
│   └── ghidra-notes.md
├── screenshots/
│   └── README.md
└── samples/
    └── README.md
```

## Disclaimer

For educational and defensive analysis of devices and firmware you own or are explicitly authorized to examine. Do not extract, access, or disclose data from devices without permission.
