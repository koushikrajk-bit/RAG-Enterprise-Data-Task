
import matplotlib.pyplot as plt
from pathlib import Path

output_dir = Path(__file__).resolve().parent

configurations = [
    "Vector Only",
    "Hybrid Search",
    "Hybrid + Cross-Encoder"
]

hit_rates = [66.67, 76.67, 76.67]
latencies = [30.30, 30.68, 820.24]

# Chart 1: Retrieval accuracy
plt.figure(figsize=(9, 5))
bars = plt.bar(configurations, hit_rates)

plt.title("RAG Configuration Comparison - Source Hit Rate")
plt.ylabel("Source Hit Rate (%)")
plt.ylim(0, 100)

for bar, value in zip(bars, hit_rates):
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 1,
        f"{value:.2f}%",
        ha="center"
    )

plt.tight_layout()
plt.savefig(output_dir / "hit_rate_comparison.png", dpi=150)
plt.close()

# Chart 2: Average latency
plt.figure(figsize=(9, 5))
bars = plt.bar(configurations, latencies)

plt.title("RAG Configuration Comparison - Average Latency")
plt.ylabel("Latency (milliseconds)")

for bar, value in zip(bars, latencies):
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 10,
        f"{value:.2f} ms",
        ha="center"
    )

plt.tight_layout()
plt.savefig(output_dir / "latency_comparison.png", dpi=150)
plt.close()

print("Comparison charts created successfully.")
print("Saved: hit_rate_comparison.png")
print("Saved: latency_comparison.png")
