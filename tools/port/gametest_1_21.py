"""Forge 1.21's GameTest rules (PORT_PLAN.md, stage 1e). Run from the project folder: python tools/port/gametest_1_21.py
Forge 1.20's @GameTestHolder(ns) was the tests' namespace: their templates were ns:<template> and
-PgameTestNamespaces / forge.enabledGameTestNamespaces picked them by it. Forge 1.21 picks tests by their *batch*
name ("ns" or "ns.<...>") and @GameTestHolder's value is only a name prefix (namespace() is the templates'). So each
holder becomes @GameTestHolder(value = ns, namespace = ns), @GameTestDontPrefix goes (the prefix makes the batch
"ns.<batch>", which the filter matches), and each @GameTest's template is written out as "ns:<template>" (a template
with a ':' is used as it is, never prefixed). Safe to run twice.
"""
import io, os, re

ROOT = os.path.join("src", "main", "java")


def fix(t):
    m = re.search(r"@GameTestHolder\(([^)=]+)\)", t)
    if not m:
        return t
    ns = m.group(1).strip()
    t = t[:m.start()] + "@GameTestHolder(value = %s, namespace = %s)" % (ns, ns) + t[m.end():]
    t = re.sub(r"[ \t]*@GameTestDontPrefix[ \t]*\r?\n", "", t)
    t = re.sub(r"import net\.minecraftforge\.gametest\.GameTestDontPrefix;\r?\n", "", t)

    def tmpl(mm):
        val = mm.group(1).strip()
        if '":' in val or ":" in val.strip('"') and val.startswith('"'):
            return mm.group(0)
        return "template = %s + \":\" + %s" % (ns, val)
    t = re.sub(r"(@GameTest\([^)]*?)template = ((?:\"[^\"]*\")|[A-Za-z_][\w.]*)",
               lambda mm: mm.group(1) + tmpl(type("M", (), {"group": lambda s, i: mm.group(2) if i == 1 else mm.group(0)})()), t)
    return t


def main():
    n = 0
    for d, _, fs in os.walk(ROOT):
        for f in fs:
            if f.endswith(".java"):
                p = os.path.join(d, f)
                t = io.open(p, encoding="utf-8", newline="").read()
                if "@GameTestHolder(" not in t or "namespace = " in t.split("@GameTestHolder(", 1)[1][:200]:
                    continue
                t2 = fix(t)
                if t2 != t:
                    io.open(p, "w", encoding="utf-8", newline="").write(t2)
                    n += 1
    print("test files changed", n)


if __name__ == "__main__":
    main()
