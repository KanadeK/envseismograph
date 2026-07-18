# EnvSeismograph

EnvSeismograph 用于比较 local、CI、Docker Compose 和 Kubernetes 环境快照，解释哪些差异最可能导致运行失败。

## 快速开始

```bash
python -m pip install -e ".[dev]"
envseismograph compare examples/snapshots/local.yml examples/snapshots/ci.yml examples/snapshots/prod.yml
```

示例快照内置 12 个确定性差异，可离线复现。默认输出会掩码 secret 值，只比较存在性和哈希。

## 常用命令

```bash
make verify
make demo
make package
make release-check
```

没有 `make` 的系统可以直接运行 `scripts/` 里的 Python 脚本。

## 核心能力

- 采集并标准化运行时版本、环境变量键、端口、卷、区域设置和依赖锁条目。
- 比较 2 到 4 个快照并按严重度分类。
- 内置版本不兼容、缺失变量、路径差异、时区和编码风险规则。
- 输出终端表格、JSON 和 HTML 地震图报告。

## 隐私边界

`SECRET_KEY`、`TOKEN`、`PASSWORD`、`DATABASE_URL`、`REDIS_URL` 等敏感键不会输出原始值。工具只保留存在性和 SHA-256 哈希前缀用于比较。

## 当前状态

当前版本：`v0.1.0`。

## 文档

- [架构](docs/ARCHITECTURE.md)
- [隐私与安全](docs/PRIVACY_AND_SECURITY.md)
- [竞品抽样检索](docs/COMPETITOR_SCAN.md)
- [发布检查清单](docs/RELEASE_CHECKLIST.md)

