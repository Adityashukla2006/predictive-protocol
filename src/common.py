# common.py
import struct, time

HEADER_FMT = "!BBBBIQ"   # VERSION, TYPE, PRIORITY, FLAGS, SEQ (I), TS_MS (Q)
HEADER_SIZE = struct.calcsize(HEADER_FMT)
VERSION = 1

TYPE_DATA = 1
TYPE_ACK = 2

# PRIORITIES
PRIO_HIGH = 0
PRIO_LOW = 1

FLAG_RETX = 1 << 0

def now_ms():
    """Return integer milliseconds (ms) since epoch (high precision)."""
    return int(time.time_ns() / 1e6)

def pack_header(pkt_type, priority, flags, seq, ts_ms):
    """Pack header fields. Ensure ts_ms is integer (Q)."""
    return struct.pack(HEADER_FMT, VERSION, pkt_type, priority, flags, int(seq), int(ts_ms))

def unpack_header(buf):
    """Unpack header and return (version, type, priority, flags, seq, ts_ms)."""
    v, t, p, f, seq, ts = struct.unpack(HEADER_FMT, buf[:HEADER_SIZE])
    return v, t, p, f, seq, ts

def make_data(seq, priority, payload: bytes, is_retx=False):
    """Create a DATA packet (header + payload)."""
    flags = FLAG_RETX if is_retx else 0
    hdr = pack_header(TYPE_DATA, priority, flags, seq, now_ms())
    return hdr + payload

def make_ack(seq, priority, one_way_ms=0, is_retx=False):
    """
    Create an ACK packet:
    - header (TYPE_ACK) followed by 4 bytes containing one_way_ms (unsigned 32-bit).
    """
    flags = FLAG_RETX if is_retx else 0
    hdr = pack_header(TYPE_ACK, priority, flags, seq, now_ms())
    delay_bytes = struct.pack("!I", int(one_way_ms))  # 4 bytes unsigned int
    return hdr + delay_bytes
