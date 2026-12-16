#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extract the Godot runtime game data (APK assets/) into a res:// tree."""
import os
import sys
import zipfile


def main():
    apk, out = sys.argv[1], sys.argv[2]
    z = zipfile.ZipFile(apk)
    count = 0
    total = 0
    for i in z.infolist():
        n = i.filename
        if not n.startswith("assets/"):
            continue
        if n == "assets/_cl_" or n == "assets/assets.sparsepck" or n.startswith("assets/dexopt/"):
            continue
        rel = n[len("assets/"):]
        if not rel or rel.endswith("/"):
            continue
        dest = os.path.join(out, rel.replace("/", os.sep))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "wb") as f:
            f.write(z.read(i))
        count += 1
        total += i.file_size
    print("EXTRACTED", count, "files", total, "bytes ->", out)


if __name__ == "__main__":
    main()
