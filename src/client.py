
### INITIAL CODE ###

# import socket, time
# from common import make_data, PRIO_LOW

# def main():
#     sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
#     server = ("127.0.0.1", 9000)
#     seq = 1
#     for i in range(10):
#         payload = f"hello-{i}".encode()
#         pkt = make_data(seq, PRIO_LOW, payload)
#         sock.sendto(pkt, server)
#         seq += 1
#         time.sleep(0.1)

# 2nd milestone


# import socket, time
# from common import make_data, PRIO_LOW, PRIO_HIGH
# from priority_queue import PriorityQueue

# def main():
#     sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
#     server = ("127.0.0.1", 9000)
#     seq = 1
#     pq = PriorityQueue()
#     for i in range(20):
#         if i % 3 == 0:
#             pq.push(make_data(seq, PRIO_HIGH, f"pos:{i}".encode()), PRIO_HIGH)
#         else:
#             pq.push(make_data(seq, PRIO_LOW, f"chat:{i}".encode()), PRIO_LOW)
#         seq += 1

#     while len(pq):
#         pkt = pq.pop()
#         sock.sendto(pkt, server)
#         time.sleep(0.03)  # pacing for now

# if __name__ == "__main__":
#     main()

# 3rd milestone with delay

# import socket, time, struct, select
# from common import make_data, PRIO_LOW, PRIO_HIGH, now_ms, unpack_header, TYPE_ACK
# from priority_queue import PriorityQueue
# from delay_predictor import EmaDelayPredictor

# def main():
#     sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
#     sock.bind(("0.0.0.0", 0))  # ephemeral port to receive ACKs
#     sock.setblocking(False)
#     server = ("127.0.0.1", 9000)
#     seq = 1
#     pq = PriorityQueue()
#     predictor = EmaDelayPredictor(alpha=0.2)

#     # enqueue some packets
#     for i in range(40):
#         prio = PRIO_HIGH if i % 3 == 0 else PRIO_LOW
#         payload = (f"msg:{i}").encode()
#         pq.push((seq, prio, payload), prio)
#         seq += 1

#     outstanding = {}

#     next_send_time = time.time()
#     while len(pq) or outstanding:
#         # recv ACKs non-blocking
#         r, _, _ = select.select([sock], [], [], 0.0)
#         if r:
#             data, _ = sock.recvfrom(1024)
#             v,t,p,f,ack_seq,ts = unpack_header(data)
#             if t == TYPE_ACK:
#                 (one_way_ms,) = struct.unpack("!I", data[16:20])
#                 est = predictor.update(one_way_ms)
#                 outstanding.pop(ack_seq, None)
#                 print(f"ACK {ack_seq} one_way={one_way_ms}ms est={est:.1f}ms")

#         # send next if time
#         if time.time() >= next_send_time and len(pq):
#             s, prio, payload = pq.pop()
#             pkt = make_data(s, prio, payload)
#             sock.sendto(pkt, server)
#             outstanding[s] = now_ms()
#             # temporary pacing (will be controlled next step)
#             next_send_time = time.time() + 0.02

#         time.sleep(0.001)

# if __name__ == "__main__":
#     main()

# 4th milestone with rate control and loss tracking

# import socket, time, struct, select
# from collections import deque

# from common import make_data, PRIO_LOW, PRIO_HIGH, now_ms, unpack_header, TYPE_ACK
# from priority_queue import PriorityQueue
# from delay_predictor import EmaDelayPredictor
# from rate_controller import RateController


# def main():
#     sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
#     sock.bind(("0.0.0.0", 0))  # ephemeral port to receive ACKs
#     sock.setblocking(False)
#     server = ("127.0.0.1", 9000)

#     seq = 1
#     pq = PriorityQueue()
#     predictor = EmaDelayPredictor(alpha=0.2)
#     rc = RateController()

#     # track lost/acked packets
#     window = deque(maxlen=50)
#     last_feedback_time = time.time()

#     # enqueue packets
#     for i in range(40):
#         prio = PRIO_HIGH if i % 3 == 0 else PRIO_LOW
#         payload = (f"msg:{i}").encode()
#         pq.push((seq, prio, payload), prio)
#         seq += 1

#     outstanding = {}  # seq -> send_time
#     next_send_time = time.time()

#     while len(pq) or outstanding:
#         now = now_ms()

#         # ✅ Receive ACKs
#         r, _, _ = select.select([sock], [], [], 0.0)
#         if r:
#             data, _ = sock.recvfrom(1024)
#             v, t, p, f, ack_seq, ts = unpack_header(data)
#             if t == TYPE_ACK:
#                 (one_way_ms,) = struct.unpack("!I", data[16:20])
#                 predictor.update(one_way_ms)
#                 if ack_seq in outstanding:
#                     outstanding.pop(ack_seq)
#                     window.append(1)  # mark success
#                 print(f"ACK {ack_seq} delay={one_way_ms}ms est={predictor.get():.1f}ms")

#         # ✅ Detect packet timeouts = loss
#         lost_packets = []
#         for s, send_time in list(outstanding.items()):
#             if now - send_time > 300:  # 300ms timeout
#                 lost_packets.append(s)
#                 window.append(0)  # mark lost

#         for s in lost_packets:
#             outstanding.pop(s, None)
#             # ❗ We are NOT retransmitting yet (that comes later step)
#             print(f"LOSS detected for seq {s}")

#         # ✅ Every 100ms: adjust rate using delay + loss
#         if time.time() - last_feedback_time > 0.1:
#             loss_recent = 1 - (sum(window) / len(window)) if len(window) else 0.0
#             est = predictor.get()
#             interval = rc.on_feedback(est, loss_recent)
#             print(f"[RATE] interval={interval:.3f}s delay={est:.1f}ms loss={loss_recent:.2%}")
#             last_feedback_time = time.time()

#         # ✅ Send next packet if time
#         if time.time() >= next_send_time and len(pq):
#             s, prio, payload = pq.pop()
#             pkt = make_data(s, prio, payload)
#             sock.sendto(pkt, server)

#             outstanding[s] = now_ms()
#             next_send_time = time.time() + rc.get_interval()

#         time.sleep(0.001)


# if __name__ == "__main__":
#     main()

# 5th milestone
import csv
import socket, time, struct, select
from collections import deque

from common import (
    make_data, PRIO_LOW, PRIO_HIGH, now_ms,
    unpack_header, TYPE_ACK, HEADER_SIZE
)
from priority_queue import PriorityQueue
from delay_predictor import EmaDelayPredictor
from rate_controller import RateController
from loss_handler import LossHandler


def main():
    # Create UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("0.0.0.0", 0))
    sock.setblocking(False)

    # ⚙️ Server address — replace with your target if needed
    server = ("127.0.0.1", 9000)

    seq = 1
    pq = PriorityQueue()
    predictor = EmaDelayPredictor(alpha=0.2)
    rc = RateController()
    lh = LossHandler(max_retx=2)

    # Tracking variables
    window = deque(maxlen=50)
    last_feedback_time = time.time()
    loss_recent = 0.0
    recent_delays = deque(maxlen=20)  # for jitter calculation

    # Open metrics log
    log_file = open("metrics.csv", "w", newline="")
    csv_writer = csv.writer(log_file)
    csv_writer.writerow([
        "timestamp", "seq", "delay_ms", "ema_delay",
        "loss_rate", "interval", "priority", "jitter_ms"
    ])

    # Enqueue sample packets (simulate mixed traffic)
    for i in range(60):
        prio = PRIO_HIGH if i % 3 == 0 else PRIO_LOW
        payload = (f"msg:{i}").encode()
        pq.push((seq, prio, payload, False), prio)
        seq += 1

    outstanding = {}  # seq -> (send_time, prio, payload, is_retx)
    next_send_time = time.time()

    print("🚀 Client started. Sending packets...")

    while len(pq) or outstanding:
        now = now_ms()

        # ✅ Receive ACKs
        r, _, _ = select.select([sock], [], [], 0.0)
        if r:
            data, _ = sock.recvfrom(1024)
            v, t, p, f, ack_seq, ts = unpack_header(data)
            if t == TYPE_ACK:
                (one_way_ms,) = struct.unpack("!I", data[HEADER_SIZE:HEADER_SIZE+4])
                predictor.update(one_way_ms)

                # Compute jitter
                if len(recent_delays) >= 1:
                    jitter_ms = abs(one_way_ms - recent_delays[-1])
                else:
                    jitter_ms = 0.0
                recent_delays.append(one_way_ms)

                # Remove from outstanding, mark as ACKed
                if ack_seq in outstanding:
                    send_time, prio, payload, is_retx = outstanding.pop(ack_seq)
                    lh.clear(ack_seq)
                    window.append(1)
                    prio_str = "HIGH" if prio == PRIO_HIGH else "LOW"
                else:
                    prio_str = "LOW"

                print(f"ACK {ack_seq} delay={one_way_ms}ms est={predictor.get():.1f}ms jitter={jitter_ms:.2f}ms")

                # Write metrics
                csv_writer.writerow([
                    time.time(),
                    ack_seq,
                    one_way_ms,
                    predictor.get(),
                    loss_recent,
                    rc.get_interval(),
                    prio_str,
                    jitter_ms
                ])
                log_file.flush()

        # ✅ Timeout → selective retransmit
        lost = []
        for s, (send_time, prio, payload, is_retx) in list(outstanding.items()):
            if now - send_time > 300:
                lost.append(s)

        for s in lost:
            send_time, prio, payload, is_retx = outstanding.pop(s)
            window.append(0)

            if lh.should_retransmit(s, prio):
                print(f"🔁 RETX scheduled seq={s}")
                pq.push((s, prio, payload, True), PRIO_HIGH)
            else:
                print(f"❌ DROP seq={s} (max retx or low priority)")

        # ✅ Rate control update every 100ms
        if time.time() - last_feedback_time > 0.1:
            loss_recent = 1 - (sum(window) / len(window)) if len(window) else 0.0
            est = predictor.get()
            interval = rc.on_feedback(est, loss_recent)
            print(f"[RATE] interval={interval:.3f}s est={est:.1f}ms loss={loss_recent:.2%}")

            csv_writer.writerow([
                time.time(),
                None,
                None,
                est,
                loss_recent,
                interval,
                None,
                None
            ])
            log_file.flush()
            last_feedback_time = time.time()

        # ✅ Send next packet (rate-controlled)
        if time.time() >= next_send_time and len(pq):
            s, prio, payload, is_retx = pq.pop()
            pkt = make_data(s, prio, payload, is_retx=is_retx)
            sock.sendto(pkt, server)

            outstanding[s] = (now_ms(), prio, payload, is_retx)
            next_send_time = time.time() + rc.get_interval()

        time.sleep(0.001)

    print("✅ Transmission complete.")
    log_file.close()


if __name__ == "__main__":
    main()



