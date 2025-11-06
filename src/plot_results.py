import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("metrics.csv")

# Drop empty rows where info missing
df_delay = df.dropna(subset=["delay_ms"])
df_rate = df.dropna(subset=["interval"])
df_loss = df.dropna(subset=["loss_rate"])

# Plot delay
plt.figure()
plt.plot(df_delay["timestamp"], df_delay["delay_ms"])
plt.title("Packet Delay Over Time")
plt.xlabel("Time")
plt.ylabel("Delay (ms)")
plt.show()

# EMA delay
plt.figure()
plt.plot(df_delay["timestamp"], df_delay["ema_delay"])
plt.title("Predicted Delay (EMA)")
plt.xlabel("Time")
plt.ylabel("EMA Delay (ms)")
plt.show()

# Rate interval
plt.figure()
plt.plot(df_rate["timestamp"], df_rate["interval"])
plt.title("Sending Interval Over Time (Congestion Control)")
plt.xlabel("Time")
plt.ylabel("Interval (s)")
plt.show()

# Loss rate
plt.figure()
plt.plot(df_loss["timestamp"], df_loss["loss_rate"])
plt.title("Loss Rate Over Time")
plt.xlabel("Time")
plt.ylabel("Loss")
plt.show()
