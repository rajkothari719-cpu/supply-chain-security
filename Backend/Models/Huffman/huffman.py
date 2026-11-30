from __future__ import annotations

import heapq
import itertools
import os
from collections import Counter
from dataclasses import dataclass
from typing import Dict, Optional, Tuple

import pandas as pd

try:
    # pyrefly: ignore [missing-import]
    from sqlalchemy import create_engine, text
    SQLALCHEMY_AVAILABLE = True
except ImportError:
    SQLALCHEMY_AVAILABLE = False


def fetch_telemetry(limit: int = 5) -> pd.DataFrame:
    required = ["DB_USER", "DB_PASSWORD", "DB_HOST", "DB_NAME"]
    have_creds = SQLALCHEMY_AVAILABLE and all(os.environ.get(k) for k in required)

    if have_creds:
        db_user = os.environ["root"]
        db_password = os.environ["ninja97"]
        db_host = os.environ["localhost"]
        db_port = os.environ.get("DB_PORT", "3306")
        db_name = os.environ["supply_chain_security_db"]

        engine = create_engine(
            f"mysql+mysqlconnector://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
        )
        query = text(
            "SELECT gps_coordinates AS Location, temperature AS Temperature, "
            "humidity AS Humidity FROM shipment_telemetry LIMIT :limit"
        )
        try:
            with engine.connect() as conn:
                df = pd.read_sql(query, con=conn, params={"limit": limit})
            engine.dispose()
            return df
        except Exception as exc:
            print(f"[warn] DB fetch failed ({exc}); falling back to synthetic data.")

    print(
        "[info] Using synthetic demo telemetry. "
        "Set DB_USER / DB_PASSWORD / DB_HOST / DB_NAME to use a real database."
    )
    return pd.DataFrame(
        {
            "Location": [
                "40.7128,-74.0060",
                "34.0522,-118.2437",
                "41.8781,-87.6298",
                "29.7604,-95.3698",
                "47.6062,-122.3321",
            ],
            "Temperature": [22.47, 21.83, 23.15, 24.02, 20.91],
            "Humidity": [60.12, 58.34, 55.76, 62.40, 57.88],
        }
    )


def build_packet(df: pd.DataFrame) -> str:
    parts = [
        f"LOC:{row.Location},TMP:{round(row.Temperature, 1)},HUM:{round(row.Humidity, 1)}"
        for row in df.itertuples(index=False)
    ]
    return "|".join(parts) + "|"


@dataclass
class HuffmanNode:
    freq: int
    char: Optional[str] = None
    left: Optional["HuffmanNode"] = None
    right: Optional["HuffmanNode"] = None


def build_huffman_tree(data: str) -> HuffmanNode:
    if not data:
        raise ValueError("Cannot build a Huffman tree from empty data.")

    frequencies = Counter(data)
    tiebreaker = itertools.count()
    heap = [
        (freq, next(tiebreaker), HuffmanNode(freq=freq, char=char))
        for char, freq in frequencies.items()
    ]
    heapq.heapify(heap)

    # single distinct character: avoid an empty ("") code, which breaks decoding
    if len(heap) == 1:
        _, _, only_node = heap[0]
        return HuffmanNode(freq=only_node.freq, left=only_node)

    while len(heap) > 1:
        freq1, _, node1 = heapq.heappop(heap)
        freq2, _, node2 = heapq.heappop(heap)
        merged = HuffmanNode(freq=freq1 + freq2, left=node1, right=node2)
        heapq.heappush(heap, (merged.freq, next(tiebreaker), merged))

    return heap[0][2]


def generate_codes(root: HuffmanNode) -> Dict[str, str]:
    codes: Dict[str, str] = {}
    stack = [(root, "")]
    while stack:
        node, code = stack.pop()
        if node.char is not None:
            codes[node.char] = code or "0"
        else:
            if node.left is not None:
                stack.append((node.left, code + "0"))
            if node.right is not None:
                stack.append((node.right, code + "1"))
    return codes


def pack_bits(bitstring: str) -> Tuple[bytes, int]:
    padding = (8 - len(bitstring) % 8) % 8
    bitstring += "0" * padding
    data = bytearray(
        int(bitstring[i : i + 8], 2) for i in range(0, len(bitstring), 8)
    )
    return bytes(data), padding


def unpack_bits(data: bytes, padding: int) -> str:
    bitstring = "".join(f"{byte:08b}" for byte in data)
    return bitstring[:-padding] if padding else bitstring


def compress(data: str) -> Tuple[bytes, Dict[str, str], int]:
    root = build_huffman_tree(data)
    codes = generate_codes(root)
    bitstring = "".join(codes[ch] for ch in data)
    packed, padding = pack_bits(bitstring)
    return packed, codes, padding


def decompress(packed: bytes, codes: Dict[str, str], padding: int) -> str:
    reverse_codes = {code: ch for ch, code in codes.items()}
    bitstring = unpack_bits(packed, padding)
    result = []
    current = ""
    for bit in bitstring:
        current += bit
        if current in reverse_codes:
            result.append(reverse_codes[current])
            current = ""
    return "".join(result)


def codebook_size_bits(codes: Dict[str, str]) -> int:
    # receiver needs the codebook to decode, so it counts toward the real transmitted size
    return sum(8 + 8 + len(code) for code in codes.values())


def main() -> None:
    df = fetch_telemetry(limit=5)
    packet = build_packet(df)

    print("\nRAW TELEMETRY PACKET:")
    print(packet)

    raw_bits = len(packet.encode("utf-8")) * 8
    print(f"Raw size: {raw_bits} bits ({raw_bits // 8} bytes)")

    packed, codes, padding = compress(packet)
    compressed_bits = len(packed) * 8
    codebook_bits = codebook_size_bits(codes)
    total_bits = compressed_bits + codebook_bits

    print("\n--- HUFFMAN COMPRESSION ---")
    print(f"Compressed payload only : {compressed_bits} bits ({len(packed)} bytes)")
    print(f"Codebook overhead        : ~{codebook_bits} bits (~{codebook_bits // 8} bytes)")
    print(f"Total to transmit        : {total_bits} bits ({total_bits // 8} bytes)")

    payload_only_ratio = (1 - compressed_bits / raw_bits) * 100
    honest_ratio = (1 - total_bits / raw_bits) * 100
    print(f"\nPayload-only compression : {payload_only_ratio:.2f}%")
    print(f"Honest compression (incl. codebook): {honest_ratio:.2f}%")

    decoded = decompress(packed, codes, padding)
    assert decoded == packet, "Round-trip decompression mismatch!"
    print("\n[OK] Round-trip verified: decompressed data exactly matches the original.")


if __name__ == "__main__":
    main()