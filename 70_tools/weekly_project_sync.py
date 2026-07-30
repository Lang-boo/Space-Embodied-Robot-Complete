# -*- coding: utf-8 -*-
"""
weekly_project_sync.py — 工程仓库周期维护(扫描新增/变更 → 清点+哈希 → git 状态 → changelog → 询问提交)
用法:
  python 70_tools/weekly_project_sync.py            # 快速扫描(size+mtime), 只报告不提交
  python 70_tools/weekly_project_sync.py --deep     # 全量 sha256 深度校验
  python 70_tools/weekly_project_sync.py --yes      # 扫描后自动提交(仍会打印 changelog)
  python 70_tools/weekly_project_sync.py --yes --push
默认 repo = 迁移仓; 用 --repo <path> 指向其他克隆。
"""
import os, sys, json, csv, hashlib, subprocess, datetime, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REPO = r"F:\Space_Embodied_Robot_GITHUB_MIGRATION\MIGRATION_ROOT\GIT_REPOSITORY"
STATE = os.path.join(HERE, "sync_state.json")
CHANGELOG = os.path.join(HERE, "sync_changelog.md")
SKIP_DIRS = {".git", "__pycache__"}

def scan(repo, deep):
    files = {}
    for root, dirs, fns in os.walk(repo):
        parts = os.path.relpath(root, repo).replace(os.sep, "/").split("/")
        if any(p in SKIP_DIRS for p in parts):
            dirs[:] = []
            continue
        for fn in fns:
            fp = os.path.join(root, fn)
            rel = os.path.relpath(fp, repo).replace(os.sep, "/")
            try:
                st = os.stat(fp)
            except OSError:
                continue
            ent = {"size": st.st_size, "mtime": int(st.st_mtime)}
            if deep:
                h = hashlib.sha256()
                with open(fp, "rb") as f:
                    for c in iter(lambda: f.read(1 << 20), b""):
                        h.update(c)
                ent["sha256"] = h.hexdigest()
            files[rel] = ent
    return files

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=DEFAULT_REPO)
    ap.add_argument("--deep", action="store_true")
    ap.add_argument("--yes", action="store_true")
    ap.add_argument("--push", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    old = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {"files": {}}
    new = scan(repo, args.deep)
    oldf, newf = old["files"], new
    added = sorted(set(newf) - set(oldf))
    removed = sorted(set(oldf) - set(newf))
    changed = sorted(p for p in set(newf) & set(oldf)
                     if newf[p]["size"] != oldf[p].get("size") or newf[p]["mtime"] != oldf[p].get("mtime"))
    now = datetime.datetime.now().isoformat(timespec="seconds")

    print(f"repo: {repo}")
    print(f"files: {len(newf)} (prev {len(oldf)}) | added {len(added)} | changed {len(changed)} | removed {len(removed)}")
    for p in added[:20]: print("  +", p)
    for p in changed[:10]: print("  ~", p)
    for p in removed[:10]: print("  -", p)

    with open(CHANGELOG, "a", encoding="utf-8") as f:
        f.write(f"\n## {now} ({'deep' if args.deep else 'quick'})\n")
        f.write(f"- files {len(oldf)} → {len(newf)}; +{len(added)} ~{len(changed)} -{len(removed)}\n")
        for p in added[:50]: f.write(f"  - ADD {p}\n")
        for p in changed[:50]: f.write(f"  - MOD {p}\n")
        for p in removed[:50]: f.write(f"  - DEL {p}\n")

    # git 状态
    r = subprocess.run(["git", "-C", repo, "status", "--short"], capture_output=True, text=True)
    dirty = [l for l in r.stdout.splitlines() if l.strip()]
    print(f"git status: {len(dirty)} dirty entries")

    # 更新状态文件
    json.dump({"ts": now, "files": newf}, open(STATE, "w", encoding="utf-8"))

    if not added and not changed and not removed and not dirty:
        print("NOTHING_TO_SYNC")
        return
    if not args.yes:
        ans = input("提交这些变更? [y/N] ").strip().lower()
        if ans != "y":
            print("ABORTED_BY_USER (状态已记录, 未提交)")
            return
    msg = f"weekly sync {now[:10]}: +{len(added)} ~{len(changed)} -{len(removed)}"
    subprocess.run(["git", "-C", repo, "add", "-f", "-A"], check=True)
    subprocess.run(["git", "-C", repo, "commit", "-q", "-m", msg], check=True)
    print("committed:", msg)
    if args.push:
        env = dict(os.environ, GCM_INTERACTIVE="Never", GIT_TERMINAL_PROMPT="0")
        r = subprocess.run(["git", "-C", repo, "push", "-q", "origin", "main"], env=env)
        print("push exit:", r.returncode)

if __name__ == "__main__":
    main()
