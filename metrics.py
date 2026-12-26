import csv
import statistics
from collections import defaultdict

PATH = "latency.csv"

def log_latency(stage, seconds):
    with open(PATH, "a", newline="") as f:
        csv.writer(f).writerow([stage, f"{seconds:.3f}"])

if __name__ == "__main__":
    data = defaultdict(list)
    with open(PATH) as f:
        for stage, seconds in csv.reader(f):
            data[stage].append(float(seconds))
    for stage, values in data.items():
        print(f"{stage}: median {statistics.median(values):.2f}s, "
              f"max {max(values):.2f}s, n={len(values)}")