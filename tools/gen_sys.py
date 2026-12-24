#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""从 tools/data/sNNN.json 生成本册 skills/cangjie-sNNN-<slug>/SKILL.md，
并把该册登记进 catalog.json 与 README 追加表（只追加／替换本册行）。"""
import io
import json
import os
import sys

ROOT = r"C:\cj\sys"
DATE = "2026-12-24"

TPL = """---
name: {name}
description: |
  {desc}
source_book: {book}
source_chapter: {chapter}
tags: [{tags}]
related_skills: [{related}]
---

# {h1}

## R — 原文 (Reading)

{r}

— {chapter}

---

## I — 方法论骨架 (Interpretation)

{i}

---

## A1 — 书中的应用 (Past Application)

{a1}

---

## A2 — 触发场景 (Future Trigger) ★

### 用户会在什么情境下需要此 skill？

{a2_scene}

### 语言信号（出现这些就应激活）

{a2_signal}

### 与相邻 skill 的区分

{a2_diff}

---

## E — 可执行步骤 (Execution)

{e}

---

## B — 边界 (Boundary) ★

### 不要在以下情况使用此 skill

{b_notuse}

### 作者在书中警告的失败模式

{b_fail}

### 作者的盲点 / 时代局限

{b_blind}

### 容易混淆的邻近方法论

{b_near}

---

## 相关 skills

{compose}

## 审计信息
- **三重验证**：V1 ✓（{v1}）／V2 ✓（{v2}）／V3 ✓（{v3}）
- **证据边界说明**：{evidence}
- **来源文件**：{src}（解析稿）
- **蒸馏时间**：{date}
"""


def bullets(items, prefix="- "):
    return "\n".join(prefix + s for s in items)


def build(idx, d):
    book = d.get("book")
    src = d.get("src")
    out = []
    for c in d["cards"]:
        slug = c["slug"]
        name = "cangjie-%s-%s" % (idx, slug)
        rel = ", ".join("cangjie-%s-%s" % (idx, r) for r in c["related"])
        r_txt = "\n>\n".join("> " + line for line in c["r"])
        a1 = c["a1"]
        a1_txt = "### 案例：%s\n- **问题**：%s\n- **方法论的使用**：%s\n- **结论**：%s\n- **结果**：%s" % (
            a1["case"], a1["problem"], a1["use"], a1["conclusion"], a1["result"])
        a2 = c["a2"]
        e = c["e"]
        e_txt = "\n".join("%d. **%s**\n   - 完成标准：%s" % (n + 1, s[0], s[1]) for n, s in enumerate(e))
        e_txt += "\n   - 判停条件：%s" % c.get("stop", "动作无法在一周内落地 → 缩小到单步再试。")
        b = c["b"]
        md = TPL.format(
            name=name,
            desc=c["desc"],
            book=book,
            chapter=c["chapter"],
            tags=", ".join(c["tags"]),
            related=rel,
            h1=c["h1"],
            r=r_txt,
            i=c["i"],
            a1=a1_txt,
            a2_scene="\n".join("%d. %s" % (n + 1, s) for n, s in enumerate(a2["scene"])),
            a2_signal=bullets(a2["signal"]) + ("\n- 英文：" + a2["en"] if a2.get("en") else ""),
            a2_diff=bullets(a2["diff"]),
            e=e_txt,
            b_notuse=bullets(b["notuse"]),
            b_fail=bullets(b["fail"]),
            b_blind=bullets(b["blind"]),
            b_near=bullets(b["near"]),
            compose="\n".join("- composes-with: `cangjie-%s-%s`（%s）" % (idx, r, why)
                              for r, why in zip(c["related"], c.get("compose_why", c["related"]))),
            v1=c["v1"], v2=c["v2"], v3=c["v3"],
            evidence=c["evidence"],
            src=src,
            date=DATE,
        )
        out.append((slug, md))
    return out


def sync(idx, book, slugs):
    cpath = os.path.join(ROOT, "catalog.json")
    cat = json.load(io.open(cpath, encoding="utf-8"))
    cat[idx] = {"book": book, "skills": ["cangjie-%s-%s" % (idx, s) for s in slugs]}
    ordered = {k: cat[k] for k in sorted(cat)}
    io.open(cpath, "w", encoding="utf-8", newline="\n").write(
        json.dumps(ordered, ensure_ascii=False, indent=1) + "\n")

    rpath = os.path.join(ROOT, "README.md")
    lines = io.open(rpath, encoding="utf-8").read().split("\n")
    row = "| %s | %s | %s |" % (idx, book, ", ".join("%s-%s" % (idx, s) for s in slugs))
    first_cell = "| %s |" % idx
    hit = False
    for i, ln in enumerate(lines):
        if ln.startswith(first_cell):
            lines[i] = row
            hit = True
            break
    if not hit:
        cand = [i for i, ln in enumerate(lines) if ln.startswith("| s0")]
        last = max(cand) if cand else max(i for i, ln in enumerate(lines) if ln.startswith("| 编号"))
        lines.insert(last + 1, row)
    io.open(rpath, "w", encoding="utf-8", newline="\n").write("\n".join(lines))


def main(idx):
    path = os.path.join(ROOT, "tools", "data", idx + ".json")
    d = json.load(io.open(path, encoding="utf-8"))
    built = build(idx, d)
    for slug, md in built:
        dd = os.path.join(ROOT, "skills", "cangjie-%s-%s" % (idx, slug))
        os.makedirs(dd, exist_ok=True)
        io.open(os.path.join(dd, "SKILL.md"), "w", encoding="utf-8", newline="\n").write(md)
    sync(idx, d["book"], [s for s, _ in built])
    print("%s -> %d cards, book=%s" % (idx, len(built), d["book"]))


if __name__ == "__main__":
    for a in sys.argv[1:]:
        main(a)
