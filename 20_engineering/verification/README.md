# 核对交付文件和研究输入

[整星交付摘要表](archives.csv)列出 S29-R 两个原生包和五个 AP214 交换包。本次[发布附件](https://github.com/vehiclewaxberry/dual-arm-servicing-spacecraft/releases/tag/s29-r-native-r1)提供两套原生件。先按照[还原说明](../solidworks/README.md)生成完整 ZIP。仅持有这两包时请分别运行单文件核验。五个 AP214 包只列摘要。`payload_files` 统计业务文件，省略交换包内的 `SHA256.txt`。`archive_bytes` 和 `sha256` 针对整个压缩包。

在项目根目录运行[只读校验程序](check_archives.py)，把参数换成实际文件夹。程序使用 Python 3.10 以上版本的标准库。也可只给出其中一个压缩包的路径。

```text
python -B 20_engineering/verification/check_archives.py "S29/00_CURRENT"
python -B 20_engineering/verification/check_archives.py "S29/00_CURRENT/B2_MOTION.zip"
```

程序按文件名、长度、SHA-256 和包内清单核对。目录模式要求七包齐备，单文件模式只核对指定包。缺件、版本不同或文件损坏时返回非零状态。遇到同名旧包，请重新定位交付目录，保留原文件。

| 核验层次 | 需要什么 | 可据此判断 |
|---|---|---|
| 压缩包 | 摘要表与收到的文件 | 是否与本版分发文件逐字节一致 |
| 模型与回放 | [模型清单](../../01_project/model_inputs/research_inputs.json)、实际输入及[回放检查](../../10_research/validation/README.md) | 输入是否来自同一版本，回放参考结果能否重现 |
| 工程判据 | 交付目录内的 `verify_current.py --archives`、原始记录和判据表 | 已记录工况的检查覆盖范围和未满足项 |

校验过程不启动 SolidWorks，不执行新的动力学计算。重新生成或压缩的文件即使看起来相同，摘要也可能不同。

[返回工程目录](../README.md)
