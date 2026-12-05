"""Командын нэр/alias давхцлыг шалгана (discord.py суулгаагүй байсан ч ажиллана). Давхцал байвал бот асахдаа
CommandRegistrationError өгч унадаг. Ажиллуулах: python3 -I tools/selftest_cmds.py"""
import ast
import collections
import glob
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def val(n):
    return n.value if isinstance(n, ast.Constant) else None


def collect():
    reg = collections.defaultdict(list)
    for f in sorted(glob.glob(os.path.join(ROOT, "cogs", "*.py"))) + [os.path.join(ROOT, "main.py")]:
        tree = ast.parse(open(f, encoding="utf-8").read())
        for n in ast.walk(tree):
            if not isinstance(n, (ast.AsyncFunctionDef, ast.FunctionDef)):
                continue
            for d in n.decorator_list:
                if not (isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute) and d.func.attr in ("command", "group")):
                    continue
                o = d.func.value
                if not (isinstance(o, ast.Name) and o.id == "commands"):     # group.command = дэд команд
                    continue
                name, aliases = n.name, []
                for k in d.keywords:
                    if k.arg == "name":
                        name = val(k.value)
                    if k.arg == "aliases":
                        aliases = [val(e) for e in k.value.elts]
                for x in [name] + aliases:
                    reg[str(x).lower()].append(f"{os.path.basename(f)}:{n.name}")
    return reg


reg = collect()
dups = {k: v for k, v in reg.items() if len(v) > 1}
for k, v in sorted(dups.items()):
    print("ДАВХЦАЛ:", k, v)
print(f"{len(reg)} команд/alias шалгагдлаа, давхцал: {len(dups)}")
sys.exit(1 if dups else 0)
