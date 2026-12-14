# Strings analysis

## Objective

Extract printable strings from the application partition and use them as leads for static analysis.

## Reproduction

```bash
strings -a -n 4 app0.bin | grep -E '4829|SMART LOCK|Enter PIN|UNLOCKED|DENIED'
```

Recorded output:

```text
== SMART LOCK v1.0 ==
Enter PIN:
UNLOCKED
DENIED
4829
```

## Selected observations

| String | Context / location | Interpretation | Confidence |
|---|---|---|---|
| `== SMART LOCK v1.0 ==` | Extracted `app0.bin`; exact string offset not recorded | Banner for the lab smart-lock application | High |
| `Enter PIN:` | Extracted `app0.bin`; exact string offset not recorded | Application prompt requesting a PIN | High |
| `UNLOCKED` | Extracted `app0.bin`; exact string offset not recorded | Success/status message in the demo | High |
| `DENIED` | Extracted `app0.bin`; exact string offset not recorded | Failure/status message in the demo | High |
| `4829` | Application-relative offset `0x89c5`; bytes `34 38 32 39 00` | Plaintext demonstration PIN string followed by a null terminator | High for presence in the binary; runtime cross-reference not fully traced |

## Byte-level verification

The recorded command was:

```bash
xxd -s 0x89c5 -l 5 app0.bin
```

The expected byte sequence was:

```text
34 38 32 39 00
```

These bytes encode ASCII `4`, `8`, `2`, `9`, followed by a null terminator. The full flash dump location is `0x189c5`, calculated from the `app0` start offset:

```text
0x10000 + 0x89c5 = 0x189c5
```

## Analysis

The banner and prompt/result strings are consistent with the known behavior of the author-created Smart Lock v1.0 demonstration firmware. The PIN string was present in the same extracted application image and was inspected at the recorded offset.

The PIN was intentionally included in this lab firmware. The finding demonstrates that a secret stored as a plaintext string in firmware can be recovered by someone who obtains and inspects the image. It is not evidence that a third-party product was compromised.

The PIN's complete cross-reference chain and authentication control flow were not traced. Therefore, this analysis does not claim a full reconstruction of the authentication logic or an authentication bypass.

## Sensitive-data review

The value `4829` is a deliberately created demonstration PIN. Do not add real device passwords, Wi-Fi credentials, API tokens, private keys, certificates, serial numbers, personal data, or internal hostnames to this repository. Review all screenshots before committing them.

## Conclusion

Basic string extraction exposed application-identifying messages and a readable hardcoded PIN in the demonstration firmware. This illustrates why reusable secrets should not be embedded directly in firmware as plaintext. The result is limited to the author's own lab firmware and does not establish a vulnerability in a commercial or third-party device.
