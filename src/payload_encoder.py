#!/usr/bin/env python3
"""
Custom Payload Encoder & Obfuscation Framework
Educational tool for understanding evasion techniques
"""

import base64
from datetime import datetime
from pathlib import Path


# ========== ENCODING MODULE ==========

class PayloadEncoder:
    """Supports Base64, XOR, and ROT13 encoding/decoding"""

    def __init__(self, payload):
        self.original_payload = payload
        self.encoded_versions = {}

    def encode_base64(self):
        """Base64 encoding"""
        encoded = base64.b64encode(self.original_payload.encode()).decode()
        self.encoded_versions['Base64'] = encoded
        return encoded

    def decode_base64(self, encoded):
        """Base64 decoding"""
        return base64.b64decode(encoded.encode()).decode()

    def encode_xor(self, key):
        """XOR encoding with user-defined key (0-255)"""
        encoded_bytes = bytes([ord(c) ^ key for c in self.original_payload])
        hex_encoded = encoded_bytes.hex()
        self.encoded_versions['XOR'] = hex_encoded
        return hex_encoded

    def decode_xor(self, hex_encoded, key):
        """XOR decoding with same key"""
        encoded_bytes = bytes.fromhex(hex_encoded)
        return ''.join(chr(b ^ key) for b in encoded_bytes)

    def encode_rot13(self):
        """ROT13 substitution cipher"""
        encoded = ''
        for char in self.original_payload:
            if char.isalpha():
                base = ord('a') if char.islower() else ord('A')
                encoded += chr((ord(char) - base + 13) % 26 + base)
            else:
                encoded += char
        self.encoded_versions['ROT13'] = encoded
        return encoded

    def decode_rot13(self, encoded):
        """ROT13 decoding (same as encoding - symmetric)"""
        decoded = ''
        for char in encoded:
            if char.isalpha():
                base = ord('a') if char.islower() else ord('A')
                decoded += chr((ord(char) - base + 13) % 26 + base)
            else:
                decoded += char
        return decoded


# ========== EVASION TESTING MODULE ==========

class EvasionTester:
    """Simulates basic signature-based detection"""

    def __init__(self, signatures):
        self.signatures = signatures

    def test_payload(self, payload):
        """Check if payload matches any known signatures"""
        matched = [sig for sig in self.signatures if sig.lower() in payload.lower()]
        return {
            'detected': len(matched) > 0,
            'matched_signatures': matched
        }


# ========== REPORTING ENGINE ==========

class Reporter:
    """Generates structured evasion report"""

    @staticmethod
    def generate_report(original, encoded_versions, detection_results, decoded_versions):
        lines = []
        lines.append("=" * 70)
        lines.append("  PAYLOAD ENCODING & OBFUSCATION REPORT")
        lines.append(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("=" * 70)

        # Original payload
        lines.append("\n[ORIGINAL PAYLOAD]")
        lines.append(f"  {original}")
        lines.append(f"  Length: {len(original)} chars")

        # Encoded versions + decoded verification
        lines.append("\n" + "=" * 70)
        lines.append("ENCODED VERSIONS:")
        lines.append("-" * 70)
        for method, encoded in encoded_versions.items():
            lines.append(f"\n[{method} - Encoded]")
            lines.append(f"  {encoded}")
            lines.append(f"  Length: {len(encoded)} chars")
            if method in decoded_versions:
                lines.append(f"[{method} - Decoded]")
                lines.append(f"  {decoded_versions[method]}")

        # Evasion test results
        lines.append("\n" + "=" * 70)
        lines.append("EVASION TEST RESULTS:")
        lines.append("-" * 70)

        bypassed = 0
        detected = 0
        for method, result in detection_results.items():
            if result['detected']:
                status = "DETECTED ✓"
                detected += 1
            else:
                status = "BYPASSED ✗"
                bypassed += 1
            lines.append(f"\n[{method}]: {status}")
            if result['matched_signatures']:
                lines.append(f"  Matched Signatures: {', '.join(result['matched_signatures'])}")

        # Summary & evasion insights
        total = detected + bypassed
        bypass_rate = (bypassed / total * 100) if total > 0 else 0
        lines.append("\n" + "=" * 70)
        lines.append("SUMMARY & EVASION INSIGHTS:")
        lines.append("-" * 70)
        lines.append(f"  Total methods tested : {total}")
        lines.append(f"  Detected             : {detected}")
        lines.append(f"  Bypassed             : {bypassed}")
        lines.append(f"  Bypass Rate          : {bypass_rate:.1f}%")
        lines.append("=" * 70)

        return "\n".join(lines)


# ========== MAIN ==========

def main():
    print("\n🔒 Custom Payload Encoder & Obfuscation Framework")
    print("=" * 70)

    # Step 1: Input payload
    print("\n📝 Enter your test payload:")
    payload = input("  > ").strip()
    if not payload:
        payload = "powershell.exe -ExecutionPolicy Bypass -Command whoami"
        print(f"  Using default: {payload}")

    # Step 2: XOR key selection
    print("\n🔑 Enter XOR key (0-255) or press Enter for default [66]:")
    try:
        xor_input = input("  > ").strip()
        xor_key = int(xor_input) if xor_input else 66
        if not 0 <= xor_key <= 255:
            raise ValueError
    except ValueError:
        print("  Invalid key. Using default: 66")
        xor_key = 66
    print(f"  XOR Key: {xor_key}")

    # Step 3: Encode
    encoder = PayloadEncoder(payload)
    encoded_versions = {
        'Base64': encoder.encode_base64(),
        'XOR'   : encoder.encode_xor(xor_key),
        'ROT13' : encoder.encode_rot13(),
    }

    # Decode each to verify reversibility
    decoded_versions = {
        'Base64': encoder.decode_base64(encoded_versions['Base64']),
        'XOR'   : encoder.decode_xor(encoded_versions['XOR'], xor_key),
        'ROT13' : encoder.decode_rot13(encoded_versions['ROT13']),
    }

    # Step 4: Evasion testing
    signatures = ['powershell', 'cmd', 'exec', 'whoami', 'download', 'invoke', 'bypass']

    tester = EvasionTester(signatures)
    detection_results = {'Original': tester.test_payload(payload)}
    for method, encoded in encoded_versions.items():
        detection_results[method] = tester.test_payload(encoded)

    # Step 5: Generate & display report
    report = Reporter.generate_report(payload, encoded_versions, detection_results, decoded_versions)
    print("\n" + report)

    # Save report
    script_dir = Path(__file__).resolve().parent
    project_root = script_dir.parent
    reports_dir = project_root / 'reports'
    reports_dir.mkdir(parents=True, exist_ok=True)
    report_path = reports_dir / 'evasion_report.txt'

    with open(report_path, 'a', encoding='utf-8') as f:
        f.write("\n\n" + "=" * 70 + "\n")
        f.write(f"TEST RUN: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 70 + "\n")
        f.write(report)

    print("✅ Done!")


if __name__ == "__main__":
    main()
    # Base64 module 
    # XOR module added
    # After adding: # ROT13 module added
    # After adding: # EvasionTester added
    # After adding: # Reporter added
    # After adding: # Fixed report saving
    # After adding: # Fixed symbols
    