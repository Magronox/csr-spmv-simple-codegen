import pandas as pd
import matplotlib.pyplot as plt


def plot_all_metrics_spmv():
    df = pd.read_csv("timing_brainpc2_spmv.csv")
    plt.figure(figsize=(10,7))
    for col in df.columns:
        if col != "Percentage":
            plt.plot(df["Percentage"], df[col], marker="o", linestyle="-", label=col)
    plt.title("brainpc2_spmv: Percentage vs Metrics (nnz removed at end)")
    plt.xlabel("Percentage")
    plt.ylabel("Value (log scale)")
    plt.yscale('log')
    plt.gca().invert_xaxis()
    plt.grid(True, which='both', linestyle='--', linewidth=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig("brainpc2_spmv_metrics_consec.pdf")


if __name__ == "__main__":
    plot_all_metrics_spmv()
        