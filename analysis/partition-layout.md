# Partition layout analysis

## Objective

Document the ESP32 flash layout and identify the application partition used for static analysis.

## Evidence and acquisition context

- Input: `dump.bin`
- Full dump size: 4,194,304 bytes (4 MiB)
- Target: ESP32-D0WD-V3, revision 3.1; 4 MiB flash
- Parser command: `python3 esp32_image_parser.py show_partitions dump.bin`
- Parser version/revision: not recorded
- Extracted file: `app0.bin`

The parser script imported `makeelf.elf` and `esp32_firmware_reader`. `makeelf` was installed in the Python virtual environment during troubleshooting; `esp32_firmware_reader` was missing in one attempted run. The exact parser source revision and installation steps for that module were not retained.

## Partition table

Offsets and sizes below are transcribed from the recorded partition output. Type/subtype numeric fields were not retained and are therefore not guessed.

| Name | Type | Subtype | Offset | Size (hex) | Size (decimal) | Purpose |
|---|---|---|---:|---:|---:|---|
| `nvs` | Not recorded | Not recorded | `0x9000` | `0x5000` | 20,480 bytes | Non-volatile storage, commonly used for configuration data |
| `otadata` | Not recorded | Not recorded | `0xE000` | `0x2000` | 8,192 bytes | OTA update selection/state metadata |
| `app0` | Not recorded | Not recorded | `0x10000` | `0x140000` | 1,310,720 bytes | Application image extracted for analysis |
| `app1` | Not recorded | Not recorded | `0x150000` | `0x140000` | 1,310,720 bytes | Second application slot in the partition layout |
| `spiffs` | Not recorded | Not recorded | `0x290000` | `0x160000` | 1,441,792 bytes | SPIFFS file-system partition |
| `coredump` | Not recorded | Not recorded | `0x3F0000` | `0x10000` | 65,536 bytes | Core-dump storage |

## Extracting the application partition

The recorded extraction command was:

```bash
dd if=dump.bin of=app0.bin bs=1 skip=$((0x10000)) count=$((0x140000)) status=progress
```

- Source offset: `0x10000`
- Length: `0x140000` bytes (1,310,720 bytes)
- Expected extracted size: 1,310,720 bytes (1.25 MiB)

The command output reported `1310720+0 records in` and `1310720+0 records out`, with 1,310,720 bytes copied.

## Application image validation

The captured command was:

```bash
esptool --chip esp32 image_info app0.bin
```

Captured output identified `esptool.py v4.7.0` and reported:

- File size: `1310720` bytes
- Image version: `1`
- Entry point: `0x40081a78`
- Number of segments: `6`
- Checksum: `fa` (valid)
- Validation hash: `16f5a47ded2fd669421707a263ab034a2d7140177cadf0901df68371543d0ccb` (valid)

### Segment information

| Segment | Length | Load address | File offset | Flags |
|---:|---:|---:|---:|---|
| 1 | `0x115e4` | `0x3f400020` | `0x00000018` | DROM |
| 2 | `0x041c4` | `0x3ffbdb60` | `0x00011604` | BYTE_ACCESSIBLE, DRAM |
| 3 | `0x0a840` | `0x40080000` | `0x000157d0` | IRAM |
| 4 | `0x1ff74` | `0x400d0020` | `0x00020018` | IROM |
| 5 | `0x04dd0` | `0x4008a840` | `0x0003ff94` | IRAM |
| 6 | `0x00020` | `0x50000200` | `0x00044d6c` | RTC_DATA |

The earlier lab notes recorded that `app1` did not have a valid ESP32 image magic (`0xf8`) when checked. This does not establish which application slot was active when the dump was acquired.

## PIN offset relationship

The PIN bytes were observed at application-relative offset `0x89c5`. Since `app0` begins at flash offset `0x10000`, the corresponding absolute flash offset is:

```text
0x10000 + 0x89c5 = 0x189c5
```

The recorded byte sequence at both locations was `34 38 32 39 00` (ASCII `4829` plus null terminator).

## Notes and limitations

- The partition offsets and sizes are based on the recorded parser output.
- Partition type/subtype numeric values were not retained.
- The parser's exact version/revision was not recorded.
- The environment showed different esptool versions across sessions: an earlier workflow used v5.6.0, while the captured `image_info` output shown here was v4.7.0.
- A valid image in `app0` does not prove that `app0` was the active boot slot.
- Raw flash and application binaries are excluded from the public repository.
