# -*- coding: utf-8 -*-
"""生成 SKILL-INDEX.md：按册索引 + 按主题词字母索引（兼容两种 catalog 写法）。

用法：python tools/mkindex2.py <库根> <库名> [<slug 前缀，默认 cangjie>]

catalog.json 支持的两种格式：
  A) {"m001": {"book": "...", "skills": ["slug-a", "slug-b"]}}          # skills 为短 slug
  B) {"m186": {"book": "...", "skills": ["cangjie-m186-slug-a", ...]}}  # skills 为完整目录名
两种混用也可，脚本按前缀自动判断。
"""
import io, json, os, sys, collections

root = sys.argv[1]
libname = sys.argv[2]
prefix = sys.argv[3] if len(sys.argv) > 3 else "cangjie"

cat = json.load(io.open(os.path.join(root, "catalog.json"), encoding="utf-8"))
keys = sorted(cat)
total = sum(len(cat[k].get("skills", [])) for k in keys)


def full(k, s):
    """完整 skill 目录名"""
    return s if s.startswith(prefix + "-") else "%s-%s-%s" % (prefix, k, s)


def body(k, s):
    """去掉 cangjie-<册号>- 前缀后的语义 slug"""
    f = full(k, s)
    head = "%s-%s-" % (prefix, k)
    return f[len(head):] if f.startswith(head) else f


lines = []
lines.append("# SKILL-INDEX · %s" % libname)
lines.append("")
lines.append("- 册数 **%d**，skill 总数 **%d**。本文件由 `tools/mkindex2.py` 从 `catalog.json` 自动生成，勿手改。"
             % (len(keys), total))
lines.append("- 命名规则：`%s-<册号>-<语义 slug>`；册号与书名见下表，slug 与其册号见字母索引。" % prefix)
lines.append("")
lines.append("## 按册索引")
lines.append("")
lines.append("| 编号 | 书名 | 张数 | skills |")
lines.append("|---|---|---|---|")
for k in keys:
    v = cat[k]
    sk = [full(k, s) for s in v.get("skills", [])]
    lines.append("| %s | %s | %d | %s |" % (k, v.get("book", ""), len(sk), ", ".join(sk)))
lines.append("")

buckets = collections.defaultdict(list)
for k in keys:
    for s in cat[k].get("skills", []):
        b = body(k, s)
        buckets[b[0].lower() if b else "_"].append((b, k))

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

out = os.path.join(root, "SKILL-INDEX.md")
io.open(out, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print("SKILL-INDEX.md: %d books, %d skills" % (len(keys), total))
