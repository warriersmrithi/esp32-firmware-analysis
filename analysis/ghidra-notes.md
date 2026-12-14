# Ghidra analysis notes

## Import details

| Field | Recorded value |
|---|---|
| Ghidra version | 12.1 |
| Input file | `app0.bin` |
| Import method | Raw Binary |
| Processor selection | Xtensa, little-endian, 32-bit |
| Exact language identifier | Not recorded |
| Image base / memory mapping | Exact setting not recorded; do not infer it from the file offset or ESP32 image entry point |
| Auto-analysis options | Exact options not recorded |
| ESP32 image entry point | `0x40081a78` (reported by esptool image metadata; not proof of Ghidra's raw-binary image base) |

## Areas examined

| Item | Address / offset | Observation | Evidence status |
|---|---|---|---|
| Application image | Imported `app0.bin` | Raw application image opened in Ghidra using Xtensa little-endian 32-bit selection | User-reported; screenshot not supplied in the starter archive |
| Hardcoded PIN data | File/application offset `0x89c5` | Value `4829` was visible; byte sequence is `34 38 32 39 00` | Independently checked with `xxd`; screenshot not supplied |
| Authentication function and cross-references | Not recorded | Full authentication control flow was not traced | Not examined/documented |

## Method recorded

The application partition was extracted from the complete flash dump. The extracted application image was imported into Ghidra as a raw binary. The PIN location identified during string and hex inspection was then viewed in Ghidra.

## Confirmed observations

- `app0.bin` was imported into Ghidra as a raw binary.
- The selected architecture was Xtensa, little-endian, 32-bit.
- The value `4829` is present at application-relative offset `0x89c5` in the extracted image.
- The bytes at that offset were independently recorded as `34 38 32 39 00`.

## Interpretation

The readable value is consistent with the intentionally hardcoded demonstration PIN in the author's Smart Lock v1.0 firmware.

## Scope and Limitations

This project demonstrates ESP32 flash acquisition, partition analysis, firmware extraction, and static inspection of a hardcoded credential.

The following aspects were not fully investigated or documented:

- Exact Ghidra language identifier used during the original import.
- Exact raw-binary image-base and memory-map configuration.
- Exact Ghidra auto-analysis configuration.
- PIN data cross-references and the complete authentication function's control flow.
- Whether the PIN is referenced by additional code paths beyond the demonstrated application behavior.

### Important Clarification

This project demonstrates the recovery of a hardcoded PIN (`4829`) from a demonstration ESP32 firmware image.

It does not claim complete reverse engineering of the authentication routine or an authentication bypass.

All screenshots included in this repository should be genuine captures from the actual analysis environment. No fabricated screenshots or analysis evidence should be used.
