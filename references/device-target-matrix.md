# 设备目标矩阵与工具选型（Device Target Matrix）

> 移动端自动化最容易犯的错不是命令写错，而是「把方法用错设备」：真机流程套到模拟器、视觉循环套到需要稳定断言的回归、云端流程假设本地 SDK 存在。本篇给决策树与矩阵，是子技能装不下的选型方法论。

## 1. 目标分类决策树

```text
Q1 设备归属与形态？
├─ 本地模拟器 / 模拟器（可随时开关、可复现）
│   ├─ 需要元素 @refs + 跨端统一命令 → agent-device 设备层
│   ├─ 无选择器 / 混合栈视觉操作 → Midscene 视觉驱动
│   └─ 需要启动/排障 AVD 或 iOS Simulator → argent-targets 供应流程
├─ 物理真机（USB / CoreDevice / 信任Pairing）
│   ├─ 先完成设备发现与信任配置 → argent-targets（kind: "device"）
│   └─ 再驱动界面 → agent-device 或 Midscene，禁止复用模拟器假设
└─ 云端设备（云模拟器 / 真机 farm / 私有网络）
    ├─ 构建产物已就绪、要跑诊断/HAR/性能 → cloud-device-farm-qa
    └─ 禁止假设本地 Android SDK / Android Studio 存在

Q2 交互信号可靠吗？
├─ 元素树稳定、需要可复现断言 → 优先 @refs / UI 树 + 只读断言
└─ 元素树空 / WebView / 游戏 / 动态画布 → 视觉驱动（截图→分析→动作）

Q3 是否需要跨多屏自主任务（跨应用搜索、下单、设置）？
├─ 是，且已获明确授权与停止边界 → 自主 phone agent 任务编排（见 §4）
└─ 否，单步/少量精确动作 → 直接设备层或视觉驱动
```

## 2. 平台 × 能力矩阵

| 目标 | `kind` / `runtimeKind` | 发现与启动 | 设备层 `@refs` | 视觉驱动 | 云端 farm |
|------|------------------------|-----------|----------------|----------|-----------|
| iOS Simulator | `simulator` | argent-targets / agent-device | ✅ | ✅（`@midscene/ios`） | ✅（对应云 iOS） |
| 物理 iPhone | `device` | USB + CoreDevice 隧道 + 信任 + 签名 | ✅ | ✅ | ✅ |
| Android Emulator（本地） | `emulator` | AVD 发现与启动 | ✅ | ✅（`@midscene/android`） | — |
| Android 真机 | `device` | USB 调试授权 | ✅ | ✅ | ✅ |
| Apple TV / Android TV / Fire TV (Vega) | `tv` / `vega` | argent-targets 专用参考 | ✅（遥控器） | 视平台而定 | 视平台而定 |
| HarmonyOS / 折叠屏 | 平台特定 | argent-targets 专用参考 | ✅ | 视平台而定 | 视平台而定 |
| 原生 macOS 应用 | `platform: "macos"` | 本地目标 | ✅ | 桌面自动化 | — |

> 路由铁律：先 `list-devices` 读取 `platform` / `kind` / `runtimeKind` / `foldable`，再选择后续命令集；不同 `kind` 的设备不能共用流程。

## 3. 工具分工与禁忌

| 工具路线 | 强项 | 禁忌 |
|----------|------|------|
| `agent-device` 设备层 | 统一 CLI/MCP/Node API、`@refs` 增量 diff、包安装与会话回收 | 安装/卸载不得绕过设备层改打裸 `adb` / `hdc` / `bm` |
| Midscene 视觉驱动 | 无 DOM/无障碍标签、跨技术栈、自然语言断言 | 禁止后台执行、禁止命令串联、禁止无截图盲判 |
| `argent-targets` 供应 | 设备发现、AVD/Simulator 启动、真机信任、TV/折叠屏/HarmonyOS | 真机流程不得用于模拟器；Mac 流程不得用于 iOS/Electron |
| `cloud-device-farm-qa` | 无本地 SDK 依赖、崩溃/日志/性能/HAR/代理一体化 | 不得假定本地 Android SDK；代理抓包须在授权测试范围内 |

## 4. 自主手机任务编排（多屏 / 跨应用）

当任务跨多个屏幕、需要判断（搜索、查订单、改设置、安装免费应用）时，可用自主 phone agent（如 Lusor 的 `lusor_agent` / `lusor_agent_status` / `lusor_agent_reply` / `lusor_stop`）：

1. `lusor_list_phones` 找在线空闲手机；未配对走 `phone-setup`；离线用只读 `lusor_check_connection` 诊断，不重新配对；忙碌时等待或先询问用户再 `lusor_stop`。
2. 写自包含 prompt：指明应用、精确目标、**停止边界**（如「确认支付前停止」）、需回报的信息；结构化输出传 JSON `schema`。
3. `lusor_agent({ phone_id, prompt, wait_seconds: 50 })` 启动；保持 `record` 默认记录，不主动关闭。
4. 按 `id` 轮询 `lusor_agent_status` 直到终态；同一任务不得重复调用 `lusor_agent`。
5. `awaiting_human` 时把问题展示给用户；普通选择用 `lusor_agent_reply` 回传，密码/验证码/支付信息要求用户在设备端应用内亲自输入，不进聊天记录。

## 5. 常见坑与规避

- **坑：会话起手先 `--help` / `devices` / `snapshot` 探测**，浪费上下文并可能改变绑定状态。*规避*：常规任务直接 `open <app>`，从返回的 `@refs` 快照起手。
- **坑：首次 iOS 模拟器 `snapshot` 打印 `Attached: <bundle id>` 后普通 `close` 以为已清理**。*规避*：明确该实例已被绑定、普通 `close` 保留应用运行；需要停止本地实例用 `--shutdown` 并核对 daemon 策略。
- **坑：延迟工具 schema 未加载，数值参数被序列化为字符串**（如 `gesture-pinch`）。*规避*：首次调用前先加载 schema。
- **坑：把物理真机 `kind: "device"` 的 USB/CoreDevice 隧道流程用于模拟器**。*规避*：以 `list-devices` 返回的 `kind` 为唯一判据。
- **坑：文本匹配用裸 `find` 触发点击**。*规避*：只读判断用 `find text "..." exists` / `is` / `get` / `wait text "..."`。

## 6. 收口清单

- [ ] 已 `list-devices` 并按 `platform`/`kind`/`runtimeKind`/`foldable` 分流
- [ ] 工具路线与目标形态一致，未混用真机/模拟器/云端假设
- [ ] 元素信号可靠性已判定（`@refs`/UI 树 vs 视觉驱动）
- [ ] 包安装/卸载、延迟 schema、服务回收作用域均符合对应约束
- [ ] 自主任务的停止边界与人工接管通道已写明
