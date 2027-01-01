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

### 服务行为样例（离线审查草案）

[合成用例](examples/service-cases.json)只用于跨语言对照模拟行为，不属于 0.1 设备或卡片契约。`demo-1`、权限、事件和错误名都是测试约定，不表示已发布接口或 SDK。上面的入口会一并运行；也可用 Python 3.11+ 单独执行 `python conformance/service_cases.py`，只需标准库。

- 每个 `case` 从空状态和零次调用开始。用 `context` 覆盖 `defaults` 的同名字段（数组整体替换），固定使用 `now`，在同一上下文按 `steps` 顺序执行。`expect` 只用于比对：`events` 是本步有序事件，`error` 成功时为 `null`，`calls` 是本例截至该步的模拟服务累计调用次数。
- `query` 查询 `export.status`，需 `read`；`request` 申请模拟 `reminder.create`，需 `write` 和未来时间（本组仅用 UTC，`time` 不带偏移）。目标 `services` 不授予权限，`display` 不能写入。未知版本或任一未知权限均拒绝。
- 提醒按调用者、目标、服务和 `key` 关联。`confirm` 只执行等待中的原参数；`cancel` 在确认前取消，迟到确认不得调用。完成后同键重试按 JSON 对象内容比较参数，忽略字段顺序；同参复用，异参冲突，均不再调用。

模拟不创建真实提醒，不验证身份、跨时区转换、并发、持久化或网络重试，也不证明设备已支持这些行为。

## 反馈与授权

提交问题时请使用合成数据和最小复现，避免上传真实设备标识、凭据、会话或客户资料。仓库内可授权的原创规范、样例和校验代码使用 [Apache License 2.0](LICENSE)。
