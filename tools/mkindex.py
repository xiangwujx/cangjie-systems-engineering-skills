# -*- coding: utf-8 -*-
"""生成 SKILL-INDEX.md：按册索引 + 按 slug 首词字母索引。
用法：python tools/mkindex.py <库根> <库名> [<前缀字母>]
"""
import io, json, os, sys, collections

root = sys.argv[1]
libname = sys.argv[2]
prefix = sys.argv[3] if len(sys.argv) > 3 else "cangjie"

cat = json.load(io.open(os.path.join(root, "catalog.json"), encoding="utf-8"))
keys = sorted(cat)
total = sum(len(cat[k]["skills"]) for k in keys)

lines = []
lines.append("# SKILL-INDEX · %s" % libname)
lines.append("")
lines.append("- 册数 **%d**，skill 总数 **%d**。本文件由 `tools/mkindex.py` 从 `catalog.json` 自动生成，勿手改。" % (len(keys), total))
lines.append("- 命名规则：`%s-<册号>-<语义 slug>`；册号与书名见下表，slug 与其册号见字母索引。" % prefix)
lines.append("")
lines.append("## 按册索引")
lines.append("")
lines.append("| 编号 | 书名 | 张数 | skills |")
lines.append("|---|---|---|---|")
for k in keys:
    v = cat[k]
    sk = ["%s-%s" % (k, s) for s in v["skills"]]
    lines.append("| %s | %s | %d | %s |" % (k, v["book"], len(sk), ", ".join(sk)))
lines.append("")

# 字母索引：去掉 cangjie-<册号>- 前缀后的 slug
buckets = collections.defaultdict(list)
for k in keys:
    for s in cat[k]["skills"]:
        body = s[len("%s-%s-" % (prefix, k)):] if s.startswith("%s-%s-" % (prefix, k)) else s
        head = body.split("-")[0]
        buckets[head[0].lower()].append((body, k))
lines.append("## 按主题词索引")
lines.append("")
lines.append("下表以 slug 首词首字母归组，便于按主题反查册号（slug 已略去 `%s-<册号>-` 前缀）。" % prefix)
lines.append("")
for L in sorted(buckets):
    items = sorted(buckets[L])
    lines.append("### %s" % L.upper())
    lines.append("")
    lines.append("；".join("%s → %s" % (b, k) for b, k in items))
    lines.append("")

io.open(os.path.join(root, "SKILL-INDEX.md"), "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print("SKILL-INDEX.md: %d books, %d skills" % (len(keys), total))
