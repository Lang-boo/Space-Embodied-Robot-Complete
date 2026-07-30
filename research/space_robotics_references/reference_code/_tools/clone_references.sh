#!/usr/bin/env bash
# 空间机器人参考工程浅克隆（用户 2026-07-28 指定清单）
# 仓库外落盘，不进项目 Git；每个仓库记录 HEAD、大小、许可证。
set -u
ROOT="F:/space_robotics_references"
LOG="$ROOT/_tools/clone_log.txt"
: > "$LOG"

declare -A REPOS=(
  [SpaceDyn]="https://github.com/Space-Robotics-Laboratory/SpaceDyn"
  [SpaceDyn_python]="https://github.com/gabrielegilardi/SpaceDyn"
  [MATLAB_space_debri_capturing_sim]="https://github.com/Space-Robotics-Laboratory/MATLAB_space_debri_capturing_sim"
  [SPART]="https://github.com/NPS-SRL/SPART"
  [spaceros_demos]="https://github.com/space-ros/demos"
  [space_robotics_bench]="https://github.com/AndrejOrsula/space_robotics_bench"
  [EXUDYN]="https://github.com/jgerstmayr/EXUDYN"
  [oresat_structure]="https://github.com/oresat/oresat-structure"
)

for name in "${!REPOS[@]}"; do
  url="${REPOS[$name]}"
  dst="$ROOT/$name"
  if [ -d "$dst/.git" ]; then
    echo "SKIP_EXISTS $name" | tee -a "$LOG"
    continue
  fi
  echo "=== CLONE $name <- $url" | tee -a "$LOG"
  if timeout 900 git clone --depth 1 "$url" "$dst" >>"$LOG" 2>&1; then
    sha=$(git -C "$dst" rev-parse HEAD 2>/dev/null)
    sz=$(du -sm "$dst" 2>/dev/null | cut -f1)
    echo "OK $name sha=$sha size_mb=$sz" | tee -a "$LOG"
  else
    echo "FAIL $name" | tee -a "$LOG"
  fi
done
echo "=== DONE ===" | tee -a "$LOG"
