#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""校验 tools/data/sNNN.json：字段完整、related 指向本册已定义 slug、卡数下限 7。"""
import io
import json
import os
import sys

ROOT = r"C:\cj\sys"
REQ = ["slug", "h1", "desc", "chapter", "tags", "related", "r", "i", "a1", "a2", "e", "b", "v1", "v2", "v3", "evidence"]


def check(idx):
    path = os.path.join(ROOT, "tools", "data", idx + ".json")
    probs = []
    if not os.path.exists(path):
        return ["NO_FILE"], 0
    try:
        d = json.load(io.open(path, encoding="utf-8"))
    except Exception as e:
        return ["JSON:" + str(e)[:80]], 0
    cards = d.get("cards", [])
    slugs = {c.get("slug") for c in cards}
    if len(cards) < 7:
        probs.append("FEW_CARDS=%d" % len(cards))
    seen = set()
    for c in cards:
        miss = [k for k in REQ if k not in c]
        if miss:
            probs.append("%s MISSING:%s" % (c.get("slug", "?"), ",".join(miss)))
        s = c.get("slug", "")
        if s in seen:
            probs.append("DUP_SLUG:" + s)
        seen.add(s)
        for rel in c.get("related", []):
            if rel not in slugs:
                probs.append("%s BAD_RELATED:%s" % (s, rel))
    return probs, len(cards)


if __name__ == "__main__":
    args = sys.argv[1:]
    bad = 0
    for idx in args:
        probs, n = check(idx)
        if probs:
            bad += 1
            for p in probs:
                print("%s %s" % (idx, p))
        else:
            print("%s cards=%d OK" % (idx, n))
    print("PROBLEMS=%d" % bad)
