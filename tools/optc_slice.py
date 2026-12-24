"""Slice the DARPA OpTC flow data on a laptop that is short of disk.

OpTC (Operationally Transparent Cyber) is in the public domain and sits on Google Drive as about a terabyte.
This script takes only the `ecar-bro` folder, which holds the network flow start events (about 100 files of
about 100 MB each). It fetches one file at a time into a temporary file, boils it down to hourly counts and
deletes it, so it needs a few hundred megabytes of free space and nothing from the big `ecar` folder.

Each output row is one hour of one kind of connection:
    hour, host, account, direction, src_ip, dest_ip, dest_port, protocol, program, count, first_time

Use (Anaconda Prompt):
    pip install -U gdown
    python optc_slice.py                     fetch and slice everything into .\\optc_slices
    python optc_slice.py --list              only list the files, fetch nothing
    python optc_slice.py --local FILE.json.gz    slice one file that is already on disk

It can be stopped and started again: files already sliced are skipped. Google limits how often a shared file
can be fetched; if a file is refused, the script waits and tries again, and then moves on and says which
files are still missing. Standard library only, apart from gdown for the fetching.
"""
import collections, csv, gzip, json, os, shutil, sys, tempfile, time

FOLDER = "1pJ5sZGrMBVtJdODKZzlH6dNTPCkF-rD9"          # the public ecar-bro folder of the OpTC release
OUT = "optc_slices"
MIN_FREE_GB = 1.5                                      # stop before the disk gets this close to full


def slice_file(path, out_path):
    """Read one gzipped file of eCAR events and write hourly counts of flow starts."""
    rows, first, n, kept = collections.Counter(), {}, 0, 0
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            n += 1
            if '"FLOW"' not in line:
                continue
            try:
                j = json.loads(line)
            except ValueError:
                continue
            if j.get("object") != "FLOW" or j.get("action") != "START":
                continue
            p = j.get("properties", {})
            ts = j.get("timestamp", "")
            program = p.get("image_path", "").replace("\\", "/").rsplit("/", 1)[-1].lower()
            key = (ts[:13], j.get("hostname", "").split(".")[0], j.get("principal", ""), p.get("direction", ""),
                   p.get("src_ip", ""), p.get("dest_ip", ""), p.get("dest_port", ""), p.get("l4protocol", ""), program)
            rows[key] += 1
            kept += 1
            if key not in first or ts < first[key]:
                first[key] = ts
    tmp = out_path + ".part"
    with gzip.open(tmp, "wt", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["hour", "host", "account", "direction", "src_ip", "dest_ip", "dest_port", "protocol", "program", "count", "first_time"])
        for key in sorted(rows):
            w.writerow(list(key) + [rows[key], first[key]])
    os.replace(tmp, out_path)
    return n, kept, len(rows)


def out_name(drive_path):
    parts = [x for x in drive_path.replace("\\", "/").split("/") if x and not x.endswith(".json.gz")]
    return "optc_flows_" + "_".join(parts[-3:]).replace(" ", "") + ".csv.gz"


def main(argv):
    os.makedirs(OUT, exist_ok=True)
    if "--local" in argv:
        path = argv[argv.index("--local") + 1]
        out = os.path.join(OUT, "optc_flows_local_" + os.path.basename(path).replace(".json.gz", "") + ".csv.gz")
        print(path, "->", out, slice_file(path, out))
        return
    import gdown
    print("Listing the ecar-bro folder on Google Drive (a minute or two) ...", flush=True)
    files = gdown.download_folder(id=FOLDER, skip_download=True, quiet=True, use_cookies=False)
    files = [(f.id, f.path) for f in files if f.path.endswith(".json.gz")]
    print(f"{len(files)} files found.", flush=True)
    if "--list" in argv:
        for fid, path in files:
            print(fid, path)
        return
    missing, limited, run = [], 0, 0
    for k, (fid, path) in enumerate(files, 1):
        out = os.path.join(OUT, out_name(path))
        if os.path.exists(out):
            print(f"[{k}/{len(files)}] already done: {path}", flush=True)
            continue
        tmp = os.path.join(tempfile.gettempdir(), "optc_part.json.gz")
        free = min(shutil.disk_usage(tempfile.gettempdir()).free, shutil.disk_usage(OUT).free) / 1e9
        if free < MIN_FREE_GB:
            print(f"\nStopped: only {free:.1f} GB of disk is free and this script keeps {MIN_FREE_GB} GB clear. "
                  f"Nothing is lost; free some space and run it again to carry on from file {k}.", flush=True)
            return
        ok = False
        for attempt in range(3):
            try:
                if os.path.exists(tmp):
                    os.remove(tmp)
                gdown.download(id=fid, output=tmp, quiet=True, use_cookies=False)
                n, kept, groups = slice_file(tmp, out)
                done = sum(os.path.getsize(os.path.join(OUT, x)) for x in os.listdir(OUT)) / 1e6
                print(f"[{k}/{len(files)}] {path}: {n:,} lines, {kept:,} flow starts, {groups:,} rows; slices so far {done:,.0f} MB", flush=True)
                ok = True
                break
            except Exception as e:                       # a refused or cut-off fetch
                text = " ".join(str(e).split())
                if "Too many users" in text:             # Google's daily limit on this file: retrying now cannot help
                    print(f"[{k}/{len(files)}] {path}: Google's download limit for this file is used up for now; skipped", flush=True)
                    limited += 1
                    break
                print(f"[{k}/{len(files)}] {path}: attempt {attempt + 1} failed ({type(e).__name__}: {text[:120]})", flush=True)
                time.sleep(30 * (attempt + 1))
        if os.path.exists(tmp):
            os.remove(tmp)
        if not ok:
            missing.append(path)
            run += 1
            if run >= 8:
                print("\nStopped: eight files in a row could not be fetched, so Google is refusing this route for now. "
                      "Nothing is lost. Files sliced so far are kept.", flush=True)
                break
        else:
            run = 0
    print("\nFinished." if not missing else f"\nFinished with {len(missing)} files still missing. Run the script again later to fetch them:")
    for path in missing:
        print("  ", path)


if __name__ == "__main__":
    main(sys.argv[1:])
