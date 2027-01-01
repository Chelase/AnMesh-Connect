# AnMesh Connect

让设备用自己的界面展示来自其他应用的状态。一个导出服务可以发出“正在导出，进度 65%”的卡片，手表只需支持文本与进度条即可展示。接收一张卡片不会授予读文件、取消任务或控制其他设备的权限。

**0.1 协议草案**包含设备与服务声明、状态卡片、合成样例和离线校验。这里尚未提供网络服务、可安装的接入 SDK 或设备联调结果。现有应用可继续使用自己的运行环境。

## 快速阅读

| 目标 | 示例 | 格式 |
| --- | --- | --- |
| 声明仅展示的设备 | [显示端](examples/device.json) | [设备 Schema](contracts/v0.1/device.schema.json) |
| 描述可查询或写入的服务 | [服务提供方](examples/provider.json) | [设备 Schema](contracts/v0.1/device.schema.json) |
| 描述导出状态和进度 | [状态卡](examples/status-card.json) | [卡片 Schema](contracts/v0.1/status-card.schema.json) |

[协议草案](docs/public-protocol.md) 说明权限、组件、时效和回退规则。[接入路线](docs/roadmap.md) 给出 API、事件通道、MCP 与轻量 SDK 的分工和验收条件。

## 本地校验

在仓库根目录执行以下命令。建议使用独立的 Python 3.11 或更高版本环境。

```sh
python -m pip install -r requirements-dev.txt
python conformance/check.py
```

依赖安装后，校验过程仅使用本仓库的合成样例，无需设备、服务账号、令牌或私有包。脚本检查结构、日期和同一列表内的标识冲突，覆盖错误版本、越界进度和未声明字段。真实接入还需核验来源、权限、当前时刻及目标能力。

## 反馈与授权

提交问题时请使用合成数据和最小复现，避免上传真实设备标识、凭据、会话或客户资料。仓库内可授权的原创规范、样例和校验代码使用 [Apache License 2.0](LICENSE)。
