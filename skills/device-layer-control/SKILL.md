---
name: device-layer-control
description: >-
  统一设备层控制：用 agent-device CLI / MCP / Node API 驱动 iOS、Android、tvOS、Android TV、Fire TV、
  HarmonyOS 与 Vega 上的应用，基于快照 @refs 完成「打开→动作→验证→关闭」闭环，并用原生命令安装/替换/卸载应用包。
  触发词："agent-device"、"设备层"、"@refs"、"安装在模拟器"、"tvOS 控制"、"设备快照"。
source:
  type: derived
  repo: callstack/agent-device
  path: skills/agent-device/SKILL.md
  version: 1.0.0
  updated: 2026-12-25
  url: https://github.com/callstack/agent-device/blob/main/skills/agent-device/SKILL.md
  upstream: https://skills.sh/callstack/agent-device/agent-device
  derives_from: "改编自 callstack/agent-device（agent-device 23674 / ios-simulator 8518 installs，⭐5887，2026-12-25 活跃，MIT）；本地化为跨端设备层闭环与命令边界约定。"
metadata:
  author: skills-repo
  category: 移动设备自动化
  difficulty: 进阶
  version: 1.0.0
---

# 统一设备层控制（Device Layer Control）

> 把 AI 变成「能直接操作真机与模拟器」的搭档：不靠手写一堆平台专属命令，而是通过统一设备层的快照与动作闭环完成跨端导航、验证与证据收集。

## 何时使用

- 需要在 iOS / Android / tvOS / Android TV / Fire TV / HarmonyOS / Vega 上打开应用并驱动界面
- 需要基于元素引用（`@refs`）点击、输入、长按、滚动、返回，并读取增量 diff 判断状态变化
- 需要安装、重装、卸载应用包，或在会话结束后按策略关闭由自己启动的模拟器/模拟器实例
- 需要收集无障碍树、VoiceOver 检查、截图或 UI 证据以定位 RN 页面显示错误值的原因

## 核心闭环

1. **起手即动作**：常规驱动任务直接 `agent-device open <app>`，不要先用 `--help` / `--version` / `devices` / `snapshot` / `screenshot` 探测；`open` 会启动会话并返回带 `@refs` 的初始交互快照。
2. **动作—判读—验证**：用 `press|click|fill|longpress <target> ... --settle`、`scroll <direction> --settle`、`back --settle` 执行动作；从打印出的 diff 继续下一步；用只读命令 `wait text "..."`、`is`、`get` 验证命名预期（`find text "..." exists` 才是只读判断，裸 `find` 会点击）。
3. **等待策略**：需要时间稳定时用 `wait stable` 或 `wait absent <selector>`，禁止 `sleep` 后盲读；下拉刷新用 `scroll refresh`；重启应用或重新加载 JS 用 `open <app> --relaunch`，仅 JS 变更用 `metro reload`（无 `reload` 命令）。
4. **收尾与生命周期**：`agent-device close` 会停止本次 `open` 启动的本地模拟器/模拟器并保留原本已在运行的实例；显式 `--shutdown` 可无条件停止本地实例，若被 daemon 策略拒绝会返回 `UNAUTHORIZED` 与 `details.reason: DAEMON_POLICY_DENIED`。
5. **包管理边界**：安装/重装/卸载统一用 `install` / `reinstall` / `uninstall`，不要用裸 `adb` / `hdc` / `bm` 绕过设备层会话与审计。
6. **专项能力**：探索式 QA 用 `agent-device help dogfood`（平台检查走 `agent-device audit`）；整应用无障碍评审用 `agent-device help accessibility`；iOS/iPadOS VoiceOver 用 `agent-device help voiceover`。

## 关键约束

- 本地 iOS 模拟器首次 `snapshot` 若打印 `Attached: <bundle id>`，说明已绑定当前屏幕上的应用；此时普通 `close` 不会关闭该应用。
- 当 `open` 启动的模拟器进程已消失或不可验证时，普通 `close` 会保留模拟器并给出告警，不要误判为清理成功。
- 跨端目标选择、模拟器/模拟器启动与真机信任配置见 [simulator-emulator-provisioning](../simulator-emulator-provisioning/SKILL.md)；纯视觉截图驱动见 [vision-driven-mobile-automation](../vision-driven-mobile-automation/SKILL.md)。

## 交付清单

- [ ] 会话从 `open <app>` 起手，动作基于 `@refs` 与 `--settle`
- [ ] 断言只用只读命令，未用裸 `find` 误点击
- [ ] 安装/重装/卸载走设备层命令，未绕过 `adb` / `hdc` / `bm`
- [ ] 结束时 `close` 或显式 `--shutdown` 的语义与设备归属已核对

目标矩阵与设备会话决策树见 [references/device-target-matrix.md](../../references/device-target-matrix.md)。
