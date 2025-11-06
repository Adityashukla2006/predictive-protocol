import streamlit as st
import pandas as pd
import time
import matplotlib.pyplot as plt
import os

# ----------------------------- #
# 🎯 Dashboard Configuration
# ----------------------------- #
st.set_page_config(page_title="Predictive Transport Protocol Dashboard", layout="wide")
st.title("🚀 Predictive Transport Protocol for Latency-Sensitive Traffic")
st.markdown("""
### Overview  
This dashboard visualizes the **performance of a custom predictive transport protocol** designed for  
**real-time applications** such as *online gaming* and *live multimedia streaming*.  

📡 The protocol dynamically adjusts sending rate, prioritizes critical packets,  
predicts delay trends, and retransmits only important packets — ensuring smoother and faster delivery.  
""")

CSV_PATH = "metrics.csv"

# ----------------------------- #
# 🎛 Sidebar Controls
# ----------------------------- #
st.sidebar.header("⚙️ Controls")
refresh_rate = st.sidebar.slider("Refresh Interval (seconds)", 0.5, 5.0, 1.0)
st.sidebar.info("Make sure the client is running and writing metrics.csv")

# ----------------------------- #
# 🧠 Data Loading
# ----------------------------- #
placeholder = st.empty()

while True:
    try:
        df = pd.read_csv(CSV_PATH)

        # Load other protocols if available
        udp_df = pd.read_csv("metrics_udp.csv") if os.path.exists("metrics_udp.csv") else pd.DataFrame()
        quic_df = pd.read_csv("metrics_quic.csv") if os.path.exists("metrics_quic.csv") else pd.DataFrame()


        if len(df) > 0:
            df = df.dropna(subset=["timestamp"])

            # Extract latest metrics
            last = df.tail(1).iloc[0]
            delay = last.get("delay_ms", 0)
            ema_delay = last.get("ema_delay", 0)
            loss = last.get("loss_rate", 0)
            interval = last.get("interval", 0)
            jitter = last.get("jitter_ms", 0)

            # Compute summary stats
            avg_delay = df["delay_ms"].dropna().mean()
            avg_loss = df["loss_rate"].dropna().mean()
            avg_interval = df["interval"].dropna().mean()
            avg_jitter = df["jitter_ms"].dropna().mean() if "jitter_ms" in df.columns else 0

            with placeholder.container():
                # ----------------------------- #
                # 🌡️ Key Metrics
                # ----------------------------- #
                st.subheader("📊 Live Network Metrics")
                col1, col2, col3, col4, col5 = st.columns(5)
                col1.metric("Current Delay (ms)", f"{delay:.2f}")
                col2.metric("Predicted Delay (EMA, ms)", f"{ema_delay:.2f}")
                col3.metric("Loss Rate (%)", f"{loss * 100:.2f}")
                col4.metric("Interval (s)", f"{interval:.3f}")
                col5.metric("Jitter (ms)", f"{jitter:.2f}")

                if loss >= 1.0:
                    st.error("⚠️ 100% packet loss detected — check your server connection!")

                st.markdown("---")

                # ----------------------------- #
                # 🧩 Priority Distribution
                # ----------------------------- #
                st.subheader("🎯 Packet Priority Distribution")

                if "priority" in df.columns:
                    high_count = len(df[df["priority"] == "HIGH"])
                    low_count = len(df[df["priority"] == "LOW"])
                    total = high_count + low_count
                    high_ratio = (high_count / total) * 100 if total > 0 else 0
                    low_ratio = (low_count / total) * 100 if total > 0 else 0

                    col1, col2 = st.columns(2)
                    col1.metric("High Priority Packets", f"{high_count} ({high_ratio:.1f}%)")
                    col2.metric("Low Priority Packets", f"{low_count} ({low_ratio:.1f}%)")

                    fig_pie, ax_pie = plt.subplots(figsize=(3, 3))
                    ax_pie.pie(
                        [high_count, low_count],
                        labels=["High", "Low"],
                        autopct="%1.1f%%",
                        colors=["#FF4B4B", "#4B9EFF"]
                    )
                    ax_pie.set_title("Priority Ratio")
                    st.pyplot(fig_pie)

                st.markdown("---")

                # ----------------------------- #
                # 📈 Delay Comparison
                # ----------------------------- #
                st.subheader("📈 Actual vs Predicted Delay Over Time")
                fig_delay, ax_delay = plt.subplots()
                ax_delay.plot(df["timestamp"], df["delay_ms"], label="Actual Delay", color="red")
                ax_delay.plot(df["timestamp"], df["ema_delay"], label="Predicted Delay (EMA)", color="blue", linestyle="--")
                ax_delay.set_xlabel("Time")
                ax_delay.set_ylabel("Delay (ms)")
                ax_delay.legend()
                st.pyplot(fig_delay)

                # ----------------------------- #
                # 📊 Delay by Priority
                # ----------------------------- #
                st.subheader("🚦 Delay by Priority (Red = High, Blue = Low)")
                fig1, ax1 = plt.subplots()
                if "priority" in df.columns:
                    high_df = df[df["priority"] == "HIGH"]
                    low_df = df[df["priority"] == "LOW"]
                    ax1.scatter(high_df["timestamp"], high_df["delay_ms"], color="red", label="High Priority", alpha=0.7)
                    ax1.scatter(low_df["timestamp"], low_df["delay_ms"], color="blue", label="Low Priority", alpha=0.7)
                ax1.set_xlabel("Time")
                ax1.set_ylabel("Delay (ms)")
                ax1.legend()
                st.pyplot(fig1)

                # ----------------------------- #
                # 📉 Loss Rate Over Time
                # ----------------------------- #
                st.subheader("📉 Loss Rate Over Time")
                fig2, ax2 = plt.subplots()
                ax2.plot(df["timestamp"], df["loss_rate"], color="orange")
                ax2.set_xlabel("Time")
                ax2.set_ylabel("Loss Rate")
                st.pyplot(fig2)

                # ----------------------------- #
                # ⏱ Sending Interval Over Time
                # ----------------------------- #
                st.subheader("⏱ Sending Interval Over Time")
                fig3, ax3 = plt.subplots()
                ax3.plot(df["timestamp"], df["interval"], color="green")
                ax3.set_xlabel("Time")
                ax3.set_ylabel("Interval (s)")
                st.pyplot(fig3)

                # ----------------------------- #
                # 🌀 Jitter Over Time
                # ----------------------------- #
                if "jitter_ms" in df.columns:
                    st.subheader("🌀 Jitter Over Time")
                    fig4, ax4 = plt.subplots()
                    ax4.plot(df["timestamp"], df["jitter_ms"], color="purple")
                    ax4.set_xlabel("Time")
                    ax4.set_ylabel("Jitter (ms)")
                    st.pyplot(fig4)

                # ----------------------------- #
                # 🧾 Summary Statistics
                # ----------------------------- #
                st.markdown("---")
                st.subheader("📘 Overall Performance Summary")
                colA, colB, colC, colD = st.columns(4)
                colA.metric("Average Delay (ms)", f"{avg_delay:.2f}")
                colB.metric("Average Jitter (ms)", f"{avg_jitter:.2f}")
                colC.metric("Average Loss (%)", f"{avg_loss * 100:.2f}")
                colD.metric("Avg Interval (s)", f"{avg_interval:.3f}")

                st.success("✅ Dashboard running. Data updating in real-time.")

                
                

        else:
            st.warning("⏳ Waiting for data... (Run the client to start logging)")

    except Exception as e:
        st.error(f"Error reading data: {e}")

    time.sleep(refresh_rate)
