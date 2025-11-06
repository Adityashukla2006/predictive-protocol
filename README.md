🚀 Smarter. Faster. Adaptive.

A next-generation network transport protocol combining the speed of UDP with the intelligence of TCP — designed for real-time communication.

🧠 Overview

Traditional transport protocols like TCP and UDP face major trade-offs:

Protocol	Strength	Weakness
TCP	Reliable delivery	High latency, slow congestion response
UDP	Low latency	No reliability or congestion control
QUIC	Modern TCP alternative	Still reactive, not predictive

💡 This project introduces a new transport protocol —
a Predictive, Priority-Based, Adaptive UDP protocol that learns network conditions in real time and optimizes performance dynamically.

🎯 Key Features
1. Predictive Delay Estimation (EMA-based)

Uses an Exponential Moving Average (EMA) to predict future delay.

Smooths out short-term jitter and detects congestion early.

Enables proactive congestion control (instead of reactive).

2. Priority-Aware Packet Scheduling

Supports High and Low priority queues.

Critical packets (like real-time control messages) are always sent first.

Non-critical packets can be delayed or dropped during congestion.

3. Selective Retransmission

Only high-priority lost packets are retransmitted.

Low-priority packets are skipped to maintain low latency.

Prevents unnecessary bandwidth wastage.

4. Adaptive Rate Control

Adjusts packet sending rate based on delay and loss.

Smoothly increases/decreases transmission rate — avoids spikes.

Inspired by delay-based congestion control (like Google’s BBR).

5. Real-Time Visualization Dashboard

Built with Streamlit.

Monitors live metrics: delay, predicted delay, loss rate, interval, and packet priority.

Displays graphs in real time for easy analysis.

⚙️ Architecture
┌────────────────────────────┐
│         CLIENT              │
│ ─────────────────────────── │
│ • Priority Queue (High/Low) │
│ • Delay Predictor (EMA)     │
│ • Rate Controller           │
│ • Loss Handler              │
│ • Metrics Logger (CSV)      │
└────────────┬───────────────┘
             │
             │  UDP Packets
             ▼
┌────────────────────────────┐
│          SERVER             │
│ ─────────────────────────── │
│ • Simulates real network:   │
│   - Base latency            │
│   - Jitter & congestion     │
│   - Random packet loss      │
│ • Sends ACK with timestamp  │
│ • Logs delay metrics        │
└────────────────────────────┘

🧩 Components
File	Purpose
client.py	Core sender logic — predictive delay, priority queue, adaptive rate
server.py	Simulated receiver — adds jitter, loss, congestion
common.py	Shared utilities (header formats, constants, timestamping)
delay_predictor.py	Implements EMA delay predictor
rate_controller.py	Manages congestion control interval
loss_handler.py	Tracks retransmissions and priority rules
priority_queue.py	Handles weighted packet queuing
metrics.csv	Logs client-side delay/loss data
server_metrics.csv	Logs server-side metrics
dashboard.py	Streamlit app to visualize metrics live
🧮 Core Algorithms
🧠 EMA Delay Prediction
ema_delay = (alpha * new_delay) + (1 - alpha) * previous_delay


α (alpha) controls sensitivity.

Small α → smoother, slower reaction.

Large α → faster adaptation to jitter.

⚙️ Adaptive Rate Control
if loss_recent > 0.02 or delay_rising:
    interval = min(max_i, interval + 0.005)  # back off
else:
    interval = max(min_i, interval * 0.95)   # increase rate


Increases interval when congestion or rising delay is detected.

Decreases interval (sends faster) when conditions improve.

🔁 Selective Retransmission
if priority == HIGH and retx_count[seq] < max_retx:
    retransmit(seq)
else:
    drop(seq)


Retransmit only important packets (High priority).

Avoids clogging the network with unnecessary retries.

📊 Live Visualization Dashboard

Run the Streamlit dashboard to monitor metrics in real time:

streamlit run dashboard.py

Dashboard Features:

📈 Delay vs Predicted Delay (EMA)

📉 Loss Rate over Time

⏱ Adaptive Sending Interval

🧩 High vs Low Priority Packet Distribution

⚙️ Dynamic Metric Updates (from metrics.csv)

🧪 Comparing Protocols
Protocol	Loss Handling	Delay Adaptation	Priority Support	Use Case
UDP	❌ None	❌ None	❌ None	Fast but unreliable
TCP	✅ Full	⚙️ Reactive	❌ None	Reliable file transfer
QUIC	✅ Full	⚙️ Reactive (RTT-based)	❌ None	Modern web transport
Predictive UDP (This)	⚙️ Smart	✅ Predictive (EMA)	✅ Supported	Real-time systems
🧠 Why This Protocol Matters

“Instead of reacting after congestion happens, my protocol learns before it happens.”

Advantages:

Proactive, not reactive

Maintains smooth throughput even under jitter

Avoids unnecessary retransmissions

Prioritizes critical packets automatically

Lightweight and extensible — runs over UDP

🔬 Experimental Scenarios

You can simulate different network environments by adjusting:

# server.py
BASE_LATENCY_MS = 40
JITTER_RANGE_MS = 10
LOSS_PROBABILITY = 0.03


or select pre-defined profiles:

NETWORK_PROFILES["WiFi"]
NETWORK_PROFILES["4G"]
NETWORK_PROFILES["Satellite"]

🧰 How to Run
1️⃣ Start the server
python server.py

2️⃣ Start the client
python client.py

3️⃣ View real-time dashboard
streamlit run dashboard.py

4️⃣ (Optional) Compare with UDP / QUIC

Run udp_client.py or quic_client.py to log baseline performance.

🧠 Real-World Applications

🎮 Real-time multiplayer gaming

📹 Video conferencing / live streaming

🚗 Vehicle-to-vehicle communication (V2V)

🌐 IoT data streaming over unreliable links

🛰 Satellite or wireless mesh networks

🧩 Future Improvements

Integrate ML-based delay prediction instead of EMA

Multi-stream congestion control (QUIC-style)

FEC (Forward Error Correction) for low-priority data

End-to-end encryption layer

👨‍💻 Author

Aditya Shukla
📧 shukla.aditya2006@gmail.com

🧠 Interests: Networking, Systems, and AI-driven Optimization