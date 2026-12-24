"""Cut the LANL login file down to what the Curry Swarm test needs. Standard library only.

Reads auth.txt.gz as a stream (it is never unpacked to disk), keeps logins that go from one computer
to another during the first 35 days, and adds up repeats within each day. Writes five small files,
one per week, next to this script.

Two ways to run it.

1. With auth.txt.gz already downloaded, from the folder that holds it:

    python lanl_slice.py

2. Without storing the 7.2 GB file at all, reading it straight from the web as it downloads
   (use this when the disk is short of space):

    curl -sL "LINK-TO-auth.txt.gz" | python lanl_slice.py -

   To carry on after a dropped connection, add the first day still missing, for example day 8:

    curl -sL "LINK-TO-auth.txt.gz" | python lanl_slice.py - 8

Expect it to take 20 to 60 minutes. It prints a line for each day it finishes.
"""
import collections
import gzip
import os
import sys
import threading
import time

SOURCE = sys.argv[1] if len(sys.argv) > 1 else "auth.txt.gz"
FIRST_DAY = int(sys.argv[2]) if len(sys.argv) > 2 else 1     # days before this are read past and not saved again
LAST_DAY = 35            # the labeled intrusions end on day 30
DAYS_PER_FILE = 7
DAY = 86400


WRITERS = []


def flush(counts, first_day, last_day, folder):
    """Write a week in the background, so reading never pauses. A pause makes the server drop the download."""
    t = threading.Thread(target=_write, args=(counts, first_day, last_day, folder))
    t.start()
    WRITERS.append(t)


def _write(counts, first_day, last_day, folder):
    name = os.path.join(folder, "lanl_remote_d%02d-%02d.csv.gz" % (first_day, last_day))
    with gzip.open(name, "wt", newline="\n", compresslevel=4) as out:
        out.write("day,user,same_user,src,dst,auth_type,logon_type,orientation,success,count,first_second\n")
        for key in sorted(counts):
            n, first = counts[key]
            out.write(",".join(str(x) for x in key) + ",%d,%d\n" % (n, first))
    print("  wrote %s (%d rows, %.1f MB)" % (os.path.basename(name), len(counts), os.path.getsize(name) / 1e6), flush=True)


def main():
    if SOURCE == "-":
        stream = gzip.open(sys.stdin.buffer, "rt", errors="replace")
        folder = os.getcwd()
        print("Reading the login file from the download stream. The first line can take a few minutes.", flush=True)
    else:
        if not os.path.exists(SOURCE):
            sys.exit("Cannot find %s. Run this from the folder that holds auth.txt.gz, or give its path." % SOURCE)
        stream = gzip.open(SOURCE, "rt", errors="replace")
        folder = os.path.dirname(os.path.abspath(SOURCE))
    counts = collections.OrderedDict()
    started = time.time()
    current_day, file_first_day, lines, kept, bad = 1, 1, 0, 0, 0
    skipping = FIRST_DAY > 1
    try:
      with stream as f:
        for line in f:
              lines += 1
              if skipping:
                  head = line[:line.find(",")]
                  if head.isdigit() and (int(head) - 1) // DAY + 1 < FIRST_DAY:
                      if lines % 20000000 == 0:
                          print("reading past earlier days: %d lines, %.0f minutes so far" % (lines, (time.time() - started) / 60), flush=True)
                      continue
                  skipping = False
                  current_day = file_first_day = FIRST_DAY
                  print("reached day %d after %d lines, saving from here" % (FIRST_DAY, lines), flush=True)
              parts = line.rstrip("\n").split(",")
              if len(parts) != 9:
                  bad += 1
                  continue
              try:
                  second = int(parts[0])
              except ValueError:
                  bad += 1
                  continue
              day = (second - 1) // DAY + 1
              if day != current_day:
                  print("day %d done: %d lines read, %d remote logins kept, %.0f minutes so far"
                        % (current_day, lines, kept, (time.time() - started) / 60), flush=True)
                  if day > LAST_DAY or (day - 1) % DAYS_PER_FILE == 0:
                      flush(counts, file_first_day, day - 1, folder)
                      counts = collections.OrderedDict()
                      file_first_day = day
                  current_day = day
                  if day > LAST_DAY:
                      break
              src_user, dst_user, src, dst = parts[1], parts[2], parts[3], parts[4]
              if src == dst:                      # a login on the machine itself, not a move between machines
                  continue
              kept += 1
              key = (day, src_user, int(src_user == dst_user), src, dst, parts[5], parts[6], parts[7], parts[8])
              hit = counts.get(key)
              if hit is None:
                  counts[key] = [1, second]
              else:
                  hit[0] += 1
    except (EOFError, OSError) as err:
        print("The download stream ended early (%s). What was read so far is being saved; days after day %d are missing."
              % (err, current_day - 1), flush=True)
    if counts:
        flush(counts, file_first_day, current_day, folder)
    for t in WRITERS:
        t.join()
    print("Finished. %d lines read, %d remote logins kept, %d malformed lines skipped, %.0f minutes."
          % (lines, kept, bad, (time.time() - started) / 60), flush=True)


if __name__ == "__main__":
    main()
