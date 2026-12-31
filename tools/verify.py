"""Check the 5 V adder at each vector midpoint. Python 3.9+, standard library."""
import csv
import math
import struct
import sys
from bisect import bisect_left
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LT = "010 111 011 100".split()
NG = "000 001 101 111 011 010 110 100".split()


def ltspice(path):
    # LTspice 24.1.9, real transient, little-endian double time + float signals
    header, data = path.read_bytes().split("Binary:\n".encode("utf-16le"), 1)
    header = header.decode("utf-16le")
    if "Flags: real forward" not in header:
        raise ValueError("Expected a real, interleaved LTspice transient")
    names = [line.split()[1].lower() for line in header.split("Variables:\n")[1].splitlines() if line.strip()]
    indices = [names.index("v(" + name + ")") for name in ("a", "b", "ci", "co", "s")]
    for row in struct.iter_unpack(f"<d{len(names)-1}f", data):
        yield (abs(row[0])*1e9, *(row[i] for i in indices))


def ngspice(path):
    with path.open() as f:
        if f.readline().lower().split() != "time v(a) v(b) v(ci) v(co) v(s)".split():
            raise ValueError("Wrong ngspice signal order")
        for line in f:
            t, *v = map(float, line.split())
            yield (t*1e9, *v)


def logic(v):
    if abs(v) <= 0.5:
        return 0
    if abs(v-5) <= 0.5:
        return 1
    raise ValueError(f"Unsettled voltage: {v} V")


def check(rows, patterns):
    time = [r[0] for r in rows]
    if not all(a < b for a, b in zip(time, time[1:])):
        raise ValueError("Non-monotonic time")
    if abs(time[0])>0.01 or abs(time[-1]-200*len(patterns))>0.01:
        raise ValueError("Incomplete run")
    for i, pattern in enumerate(patterns):
        target = 100 + 200*i
        k = bisect_left(time, target)
        if time[k] - target > target - time[k-1]:
            k -= 1
        t, *values = rows[k]
        a, b, ci, co, s = map(logic, values)
        if abs(t-target)>1 or f"{a}{b}{ci}"!=pattern or 2*co+s != a+b+ci:
            raise ValueError(f"Failed at {t} ns, expected input {pattern}, got {values}")
        yield (round(t, 6),pattern,co,s,values[-2],values[-1])


def falling_time(rows, index, start):
    hits = [t + (v[index]-2.5)*(u-t)/(v[index]-w[index])
            for (t,*v),(u,*w) in zip(rows,rows[1:])
            if start-0.1 <= t < start+10 and v[index] >= 2.5 > w[index]]
    if len(hits)!=1:
        raise ValueError("Expected one falling transition")
    return hits[0]


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python tools/verify.py circuit/run.dat OR circuit/FullAdder_28T.raw")
    path = Path(sys.argv[1])
    if path.suffix == ".raw":
        rows, patterns, name = list(ltspice(path)), LT, "ltspice"
    else:
        rows, patterns, name = list(ngspice(path)), NG, "ngspice"
    results = list(check(rows, patterns))
    edge = patterns.index("011")*200
    delay = falling_time(rows,4,edge) - falling_time(rows,0,edge)
    if not math.isfinite(delay) or delay <= 0:
        raise ValueError("Unexpected delay")
    print(f"{name}: {len(results)}/{len(patterns)} PASS, A to S falling delay {delay:.4f} ns")
    with (ROOT / "results" / (name+".csv")).open("w", newline="") as f:
        out = csv.writer(f,lineterminator="\n")
        out.writerow(["time_ns","A_B_Ci","Co","S","Co_V","S_V"])
        out.writerows(results)


if __name__=="__main__":
    main()
