> **修改说明（2026-12-01/02，GPL-3.0 §5a）：** 本 fork 新增了 CLI 目标发现、
> CLI 1.5.x 第二处资格校验的补丁、非交互入口、测试与文档。
> 详见 [`NOTICE`](NOTICE) 与 [`CHANGELOG.md`](CHANGELOG.md)。

# agy-unlock

[English](README.md) · **简体中文**

> 非官方 fork，与 AvenCores、Google 均无隶属关系，也未获其背书。
> “Antigravity”“agy” 是 Google 的产品名称，此处仅作描述性引用。

通过修补 `agy` 二进制中的两处资格校验，让 **Antigravity CLI（`agy`）**
在应用提示“账号不符合资格”的环境中可用。基于
[AvenCores/open-antigravity-patcher](https://github.com/AvenCores/open-antigravity-patcher)
（GPL-3.0）。

## 支持矩阵

| 目标 | 状态 | 说明 |
|---|---|---|
| CLI `agy` | **支持** | 已在 Windows 11 x64 + `agy` 1.5.21 上实测 |
| Antigravity Desktop（`language_server`） | 可选，沿用上游能力 | 工具**默认不会**改动它；如自行启用，风险自负 |
| Antigravity IDE（`main.js`） | **不支持** | 保留了上游补丁代码，但 2.9.0 上“account is ineligible”页面依旧出现 |
| VS Code 扩展 | 沿用上游 | 本 fork 未改动 |

## 前置条件

- Python 3.9+（运行时只依赖 `packaging`）
- 已安装并**已登录**的 Antigravity CLI（它从系统密钥环静默取凭据；本仓库不保存任何 token）
- 能访问 Google 的网络。`agy` 后端是 Go 程序，只读取环境变量
  `HTTPS_PROXY` / `HTTP_PROXY` / `ALL_PROXY`，**不读** Windows 系统代理。

```bat
set HTTPS_PROXY=http://127.0.0.1:<端口>
```
```bash
export HTTPS_PROXY=http://127.0.0.1:<端口>
```

## 快速开始

```bash
git clone https://github.com/azf-369/agy-unlock.git agy-unlock
cd agy-unlock
python -m pip install -r source/requirements.txt

# 1. 只读：目标在哪里、是否已补丁
python source/patcher/automation.py status --target agy

# 2. 打补丁（会在二进制旁生成 <agy>.agybak）
python source/patcher/automation.py patch --target agy --yes

# 3. 验证
agy models
agy -p "用一句话回答"

# 4. 恢复
python source/patcher/automation.py restore --target agy --yes
```

安装位置不标准时，用参数显式指定，不要改源码：

```bash
python source/patcher/automation.py status --target agy --path "<文件或目录>"
```

退出码：`0` 成功，`2` 未找到目标，`3` 缺少 `--yes`，`4` 事后校验失败（失败时不写入）。

## 已知限制

- **IDE 不支持**：`main.js` 与后端都可打补丁，但页面仍出现（在 Antigravity IDE 2.9.0 复现）。
- 服务端返回的 `403 SUBSCRIPTION_REQUIRED`、`LOCATION_NOT_ELIGIBLE`、HTTP 500
  属于账号/地区判定，本地补丁无法改变。
- `agy` 自动更新会覆盖补丁，更新后需重新 `patch`。
- 仅 Windows x64 经过实测；macOS/Linux 的发现逻辑存在但未验证。
- 修改未签名二进制可能触发杀软或 Smart App Control 告警。

## 文档

- [docs/VERSIONS.md](docs/VERSIONS.md) — 已验证版本与 Gate 签名
- [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) — 常见故障与处理
- [docs/REPRODUCE.md](docs/REPRODUCE.md) — 干净机器复现步骤
- [docs/README.ru.md](docs/README.ru.md) — 归档的俄文原版 README（保留作为参考与归属）

## 许可证与归属

GPL-3.0，见 [LICENSE](LICENSE)。本仓库是
[AvenCores/open-antigravity-patcher](https://github.com/AvenCores/open-antigravity-patcher)
（上游提交 `b59258f`）的衍生作品，原始代码版权归 AvenCores 及贡献者所有。

上游注明部分实现源自 QNIX-Dev 的
[eligibility-antigravity-patcher](https://github.com/QNIX-Dev/eligibility-antigravity-patcher)
（MIT），该归属予以保留。本 fork 的全部改动清单见 [NOTICE](NOTICE) 与
[CHANGELOG.md](CHANGELOG.md)，这些改动同样以 GPL-3.0 发布。

不提供任何担保，使用风险自负；修改软件可能违反其服务条款。
