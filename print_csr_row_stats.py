import os
import glob
from pathlib import Path
import csv

def parse_array(line: str, key: str, caster):
    assert line.startswith(key + "=") or line.startswith(key + "=["), f"Line does not start with {key}="
    prefix, arr_str = line.split("=", 1)
    assert prefix.strip() == key, f"Unexpected key in line: {prefix}"
    assert arr_str.strip().startswith("["), "Array must start with '['"
    assert arr_str.strip().endswith("]"), "Array must end with ']'"
    body = arr_str.strip()[1:-1]
    parts = [] if body.strip() == "" else [p.strip() for p in body.split(",")]
    values = []
    for p in parts:
        if p == "":
            continue
        values.append(caster(p))
    return values

def load_csr_file(filepath):
    with open(filepath, 'r') as f:
        lines = f.readlines()
    indptr = parse_array(lines[0].strip(), "indptr", int)
    indices = parse_array(lines[1].strip(), "indices", int)
    data = parse_array(lines[2].strip(), "data", float)
    return indptr, indices, data

def analyze_csr(indptr, indices):
    spans = []
    for i in range(len(indptr)-1):
        start = indptr[i]
        end = indptr[i+1]
        if end > start:
            row_indices = indices[start:end]
            span = max(row_indices) - min(row_indices) if len(row_indices) > 1 else 0
            spans.append(span)
    num_rows = len(spans)
    avg_span = sum(spans) / num_rows if num_rows > 0 else 0
    return num_rows, avg_span

def main():
    csr_dir = "csr_files"
    results_dir = "row_stats_results"

    os.makedirs(results_dir, exist_ok=True)
    import re
    all_files = glob.glob(os.path.join(csr_dir, "*.csr"))
    base_names = set()
    reduction_types = ["random", "consec", "truncated"]
    base_name_map = {}
    for f in all_files:
        name = Path(f).stem
        # Regex: match <base>_<reduction>_<pct>pct or just <base>
        m = re.match(r"(.+)_((?:random|consec|truncated))_\d+pct$", name)
        if m:
            base = m.group(1)
        else:
            base = name
        base_names.add(base)
        base_name_map.setdefault(base, []).append(f)
    for base in sorted(base_names):
        variants = base_name_map[base]
        # Write to CSV file for this base matrix
        csv_path = os.path.join(results_dir, f"row_stats_{base}.csv")
        with open(csv_path, "w", newline="") as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(["reduction", "density", "rows_with_nnz", "avg_nnz_span_per_nonempty_row"])
            for v in sorted(variants):
                fname = os.path.basename(v)
                # Parse reduction and density from filename, similar to eval.py
                stem = Path(fname).stem
                reduction = "original"
                density = 100
                if "_" in stem:
                    parts = stem.split("_")
                    if len(parts) >= 3 and parts[-1].endswith("pct"):
                        reduction = parts[-2]
                        try:
                            density = 100 - int(parts[-1].replace("pct", ""))
                        except Exception:
                            density = ""
                    else:
                        reduction = "original"
                        density = 100
                # Keep only original and random
                if reduction != "random" and reduction != "original":
                    continue
                # For original, always set density to 100
                if reduction == "original":
                    density = 100
                indptr, indices, data = load_csr_file(v)
                num_rows, avg_span = analyze_csr(indptr, indices)
                writer.writerow([reduction, density, num_rows, f"{avg_span:.6f}"])
        print(f"Wrote: {csv_path}")

if __name__ == "__main__":
    main()
