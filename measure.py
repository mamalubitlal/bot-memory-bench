#!/usr/bin/env python3
"""Measure the resident memory a bot library takes, right after import.

Why: every hosting guide quotes a number for python-telegram-bot or aiogram,
and the numbers are wrong because they were written years ago or measured
with a different interpreter. On a 128 MB or 256 MB slot the library decides
whether the bot starts at all, so measure it on your own machine.

Usage:
    python3 measure.py                 # measure every framework that is installed
    python3 measure.py aiogram         # measure one
    python3 measure.py --loop 5        # five runs, print every value (catch noise)

Each framework runs in a fresh process, so no measurement is polluted by another.
The value printed is VmRSS from /proc/self/status after the import and a
garbage collection, in MiB.
"""
import gc
import os
import subprocess
import sys

FRAMEWORKS = {
    "python-telegram-bot": ("telegram", "python-telegram-bot"),
    "aiogram": ("aiogram", "aiogram"),
    "discord.py": ("discord", "discord.py"),
    "telethon": ("telethon", "telethon"),
    "pyrogram": ("pyrogram", "pyrogram"),
}


def rss_mib():
    """Resident set size of this process, in MiB, from /proc/self/status."""
    with open("/proc/self/status") as fh:
        for line in fh:
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) / 1024.0
    return 0.0


def child(module):
    """Run inside the child process: import, collect, print the number."""
    base = rss_mib()
    try:
        __import__(module)
    except Exception as e:  # a missing package is a normal answer here
        print("ERR %s" % type(e).__name__)
        return
    gc.collect()
    print("%.1f %.1f" % (base, rss_mib()))


def measure(module):
    """One fresh interpreter per framework, so the numbers do not add up."""
    out = subprocess.run([sys.executable, os.path.abspath(__file__), "--child", module],
                         capture_output=True, text=True, timeout=120).stdout.strip()
    if out.startswith("ERR"):
        return None
    base, after = out.split()
    return float(base), float(after)


def main():
    args = sys.argv[1:]
    if args[:1] == ["--child"]:
        child(args[1])
        return
    loops = 1
    if "--loop" in args:
        i = args.index("--loop")
        loops = int(args[i + 1])
        del args[i:i + 2]
    names = args or list(FRAMEWORKS)
    print("python %s" % sys.version.split()[0])
    print("%-22s %8s %8s" % ("framework", "base", "after import"))
    for name in names:
        module = FRAMEWORKS.get(name, (name, name))[0]
        vals = []
        for _ in range(loops):
            got = measure(module)
            if got is None:
                break
            vals.append(got)
        if not vals:
            print("%-22s %8s %8s" % (name, "-", "not installed"))
            continue
        base = vals[0][0]
        after = sum(v[1] for v in vals) / len(vals)
        extra = " %s" % [round(v[1], 1) for v in vals] if loops > 1 else ""
        print("%-22s %7.1f %8.1f%s  MiB" % (name, base, after, extra))


if __name__ == "__main__":
    main()
