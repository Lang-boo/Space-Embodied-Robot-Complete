# Docker(可选)— 仿真侧可复现环境

> 当前阶段 **PLANNED**:以下为建议配方,尚未构建/验证镜像。Ubuntu 22.04 + Python 3.10 基线。

## 建议 Dockerfile(草案,未验证)

```dockerfile
FROM ubuntu:22.04
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3.10 python3-pip git git-lfs && rm -rf /var/lib/apt/lists/*
WORKDIR /workspace
COPY requirements.txt .
RUN pip3 install --no-cache-dir numpy scipy matplotlib pyyaml pytest pillow
# GPU/Isaac/ROS2 不在此基础镜像内, 见 CROSS_PLATFORM_SETUP.md
CMD ["bash"]
```

## 说明

- 基础镜像只覆盖纯 Python 仿真(sim_10/sim_12 一类);ROS 2 / Isaac Sim 需各自官方镜像扩展。
- 挂载仓库而不是 COPY:`docker run --rm -it -v <repo>:/workspace <image>`,保证真值文件只读语义。
- 构建前请先评审:本文件属迁移自动生成的占位草案,**不是已验证环境**。
