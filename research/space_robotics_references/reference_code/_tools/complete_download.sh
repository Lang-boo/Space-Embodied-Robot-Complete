#!/usr/bin/env bash
# 补全下载：①拉取子模块（浅克隆不会自动带）②浅克隆转完整历史
# 学习用途，全部为公开仓库的正常获取方式。
set -u
ROOT="F:/space_robotics_references"
LOG="$ROOT/_tools/complete_log.txt"
: > "$LOG"

echo "===== 阶段 1：子模块 =====" | tee -a "$LOG"
for d in "$ROOT"/*/; do
  name=$(basename "$d")
  [ "$name" = "_tools" ] && continue
  if [ -f "$d/.gitmodules" ]; then
    echo "--- $name 拉取子模块" | tee -a "$LOG"
    if timeout 1800 git -C "$d" submodule update --init --recursive >>"$LOG" 2>&1; then
      echo "OK_SUBMODULE $name" | tee -a "$LOG"
    else
      echo "FAIL_SUBMODULE $name" | tee -a "$LOG"
    fi
  fi
done

echo "===== 阶段 2：浅克隆转完整历史 =====" | tee -a "$LOG"
for d in "$ROOT"/*/; do
  name=$(basename "$d")
  [ "$name" = "_tools" ] && continue
  [ -d "$d/.git" ] || continue
  if [ -f "$d/.git/shallow" ]; then
    before=$(du -sm "$d" 2>/dev/null | cut -f1)
    echo "--- $name 解除浅克隆（当前 ${before}MB）" | tee -a "$LOG"
    if timeout 2400 git -C "$d" fetch --unshallow >>"$LOG" 2>&1; then
      after=$(du -sm "$d" 2>/dev/null | cut -f1)
      n=$(git -C "$d" rev-list --count HEAD 2>/dev/null)
      echo "OK_UNSHALLOW $name ${before}MB->${after}MB commits=$n" | tee -a "$LOG"
    else
      echo "FAIL_UNSHALLOW $name" | tee -a "$LOG"
    fi
  else
    n=$(git -C "$d" rev-list --count HEAD 2>/dev/null)
    echo "ALREADY_FULL $name commits=$n" | tee -a "$LOG"
  fi
done

echo "===== 阶段 3：拉取所有远端分支与标签 =====" | tee -a "$LOG"
for d in "$ROOT"/*/; do
  name=$(basename "$d")
  [ "$name" = "_tools" ] && continue
  [ -d "$d/.git" ] || continue
  timeout 1200 git -C "$d" fetch --all --tags >>"$LOG" 2>&1 \
    && echo "OK_FETCH_ALL $name branches=$(git -C "$d" branch -r 2>/dev/null | wc -l) tags=$(git -C "$d" tag 2>/dev/null | wc -l)" | tee -a "$LOG" \
    || echo "FAIL_FETCH_ALL $name" | tee -a "$LOG"
done

echo "===== DONE =====" | tee -a "$LOG"
