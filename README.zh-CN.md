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

## CLI

```bash
envseismograph compare SNAPSHOT.yml SNAPSHOT.yml [SNAPSHOT.yml ...] \
  --format table|json|html \
  --output report.html \
  --gate low|medium|high|critical \
  --save-baseline .envseismograph/baseline.json
```

`--gate` 在发现达到阈值的差异时返回退出码 `2`，适合 CI 阻断。

## 隐私边界

`SECRET_KEY`、`TOKEN`、`PASSWORD`、`DATABASE_URL`、`REDIS_URL` 等敏感键不会输出原始值。工具只保留存在性和 SHA-256 哈希前缀用于比较。

## 当前状态

当前版本：`v0.1.0`。

## 示例数据

`examples/snapshots/` 包含合成的 `local`、`ci`、`prod` 快照，随仓库一起授权，可离线运行。

## 竞品差异

相邻项目通常关注清单转换、通用 diff、基础设施漂移或设置合规。EnvSeismograph 的 v0.1.0 聚焦运行失败风险解释、secret 安全输出、确定性示例和 CI gate。

## FAQ

**会上传数据吗？** 不会。v0.1.0 CLI 只读取本地文件并写本地报告。

**为什么限制 2 到 4 个快照？** 这样报告更清晰，CI 阻断规则也更可预测。

**secret 为什么用哈希比较？** 可以判断是否变化，同时避免输出原始敏感值。

## 文档

- [架构](docs/ARCHITECTURE.md)
- [隐私与安全](docs/PRIVACY_AND_SECURITY.md)
- [竞品抽样检索](docs/COMPETITOR_SCAN.md)
- [发布检查清单](docs/RELEASE_CHECKLIST.md)
