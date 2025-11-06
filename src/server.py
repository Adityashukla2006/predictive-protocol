### INITIAL CODE ###

# import socket
# from common import unpack_header, TYPE_DATA

# def main():
#     sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
#     sock.bind(("0.0.0.0", 9000))
#     print("Server listening on :9000")
#     while True:
#         data, addr = sock.recvfrom(2048)
#         v,t,p,f,seq,ts = unpack_header(data)
#         if t == TYPE_DATA:
#             print(f"RX seq={seq} prio={p} size={len(data)} from {addr}")
#             # For baseline, do nothing else (or echo back if you want)

# if __name__ == "__main__":
#     main()

import socket, time, struct, csv, random
from common import unpack_header, TYPE_DATA, TYPE_ACK, pack_header, now_ms, HEADER_SIZE

# 🌍 --- Network Simulation Profile (tweak as needed) ---
BASE_LATENCY_MS = 20        # Average baseline delay (simulates network distance)
JITTER_RANGE_MS = 30        # ± range for random jitter
LOSS_PROBABILITY = 0.05     # 5% simulated packet loss
CONGESTION_WINDOW = 50      # Max packets before simulating congestion
CONGESTION_DELAY_MS = 100   # Extra delay under congestion

# Optional: multiple profiles for experiments
NETWORK_PROFILES = {
    "WiFi":      dict(BASE=25, JITTER=15, LOSS=0.02),
    "4G":        dict(BASE=60, JITTER=30, LOSS=0.05),
    "Satellite": dict(BASE=300, JITTER=100, LOSS=0.1),
    "Perfect":   dict(BASE=0, JITTER=0, LOSS=0.0)
}

# Pick a profile (change to "4G" or "Satellite" for different effects)
profile = NETWORK_PROFILES["WiFi"]
BASE_LATENCY_MS = profile["BASE"]
JITTER_RANGE_MS = profile["JITTER"]
LOSS_PROBABILITY = profile["LOSS"]

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("0.0.0.0", 9000))
    print(f"✅ Server with delay measurement listening on :9000 ({profile})")

    in_flight = 0  # to simulate congestion buildup

    with open("server_metrics.csv", "w", newline="") as log_file:
        csv_writer = csv.writer(log_file)
        csv_writer.writerow(["timestamp", "client_ip", "protocol", "seq", "delay_ms"])

        while True:
            data, addr = sock.recvfrom(2048)
            client_ip = addr[0]

            # 🛑 Ignore short/malformed packets
            if len(data) < HEADER_SIZE:
                print(f"⚠️ Short packet ({len(data)} bytes) from {client_ip} — likely UDP baseline.")
                csv_writer.writerow([time.time(), client_ip, "UDP", None, None])
                log_file.flush()
                continue

            try:
                v, t, p, f, seq, ts = unpack_header(data)
            except struct.error:
                print(f"⚠️ Malformed packet from {client_ip}, skipping.")
                continue

            if t == TYPE_DATA:
                arrival = now_ms()
                one_way = max(0, arrival - ts)

                # 🚫 Simulate random packet loss
                if random.random() < LOSS_PROBABILITY:
                    print(f"🚫 Simulated packet drop (seq={seq})")
                    continue

                # 🌩️ Simulate variable network delay and jitter
                simulated_delay = BASE_LATENCY_MS + random.uniform(-JITTER_RANGE_MS, JITTER_RANGE_MS)
                simulated_delay = max(0, simulated_delay)

                # 🧱 Simulate congestion (extra delay if too many packets in flight)
                if in_flight >= CONGESTION_WINDOW:
                    simulated_delay += CONGESTION_DELAY_MS
                    print(f"⚠️ Congestion simulated! Adding {CONGESTION_DELAY_MS}ms extra delay.")

                # Sleep to emulate network delay
                time.sleep(simulated_delay / 1000.0)
                in_flight = max(0, in_flight - 1)  # decay window

                one_way += simulated_delay

                # ✅ Send ACK with one-way delay encoded
                payload = struct.pack("!I", int(one_way))
                ack = pack_header(TYPE_ACK, p, 0, seq, now_ms()) + payload
                sock.sendto(ack, addr)

                in_flight += 1  # increase congestion counter

                # Log for analysis
                proto = "Predictive" if len(data) >= HEADER_SIZE else "UDP/Other"
                csv_writer.writerow([time.time(), client_ip, proto, seq, one_way])
                log_file.flush()

                print(f"ACK sent to {client_ip} | seq={seq} | delay={one_way:.1f}ms")

if __name__ == "__main__":
    main()


