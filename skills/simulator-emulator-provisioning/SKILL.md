---
name: simulator-emulator-provisioning
description: >-
  目标设备发现与供应：列出可用设备、启动 iOS 模拟器与 Android 模拟器、配置真机 USB/信任通道，
  处理 TV / 折叠屏 / HarmonyOS 等特殊目标，并在首次调用前加载延迟工具 schema。
  触发词："list-devices"、"启动模拟器"、"AVD"、"CoreDevice"、"真机信任"、"Apple TV"、"折叠屏"。
source:
  type: derived
  repo: software-mansion/argent
  path: packages/skills/skills/argent-targets/SKILL.md
  version: 1.0.0
  updated: 2026-12-25
  url: https://github.com/software-mansion/argent/blob/main/packages/skills/skills/argent-targets/SKILL.md
  upstream: https://skills.sh/software-mansion/argent/argent-targets
  derives_from: "改编自 software-mansion/argent（argent-targets 2829 / argent-ui-testing 2847 / argent-create-e2e 12108 installs，⭐3440，2026-12-23 活跃，Apache-2.0）；上游索引态路径 device-interact/emulator-setup 已按 git/trees 实测校正为 argent-targets/argent-ui-testing。"
metadata:
  author: skills-repo
  category: 移动设备自动化
  difficulty: 进阶
  version: 1.0.0
---

# 模拟器与真机目标供应（Simulator & Emulator Provisioning）

> 把 AI 变成「知道该把应用跑在哪台设备上」的搭档：先做设备发现与分类，再按目标类型加载对应配置，避免把真机流程误用在模拟器上或把桌面流程误用在移动端。

## 何时使用

- 尚无已启动的模拟器/模拟器，或 `list-devices` 没有目标平台条目
- Android SDK / AVD 发现失败，需要定位并启动一个 AVD
- 需要 USB / CoreDevice 隧道、设备信任与签名以驱动物理 iPhone
- 目标是 Apple TV、Android TV、Fire TV（Vega）、HarmonyOS、折叠屏或原生 Mac 应用
- 需要在回收单台设备服务时把 `stop-all-simulator-servers` 限定在 `devices: [...]`

## 核心流程

1. **先发现再加载**：先调用 `list-devices`，读取 `platform`、`kind`、`runtimeKind`、`foldable`，再按目标类型加载对应参考；常规已启动的 iOS 模拟器 / Android 模拟器 / Chromium 驱动无需额外技能。
2. **按目标分流**：
   - 启动 iOS 模拟器：无启动实例或需挑选设备时走模拟器设置流程。
   - 启动/排障 Android 模拟器：无 Android 条目、SDK 未找到、需挑选并启动 AVD 时走 AVD 排障流程。
   - 物理 iPhone（`kind: "device"`）：USB/CoreDevice 隧道、信任与签名走真机设置；驱动前再读真机交互流程。**严禁将真机流程用于模拟器。**
   - 原生 Mac 应用（`platform: "macos"`）：走 Mac 应用交互；**严禁用于 iOS 或 Electron/Chromium。**
   - TV（`runtimeKind: "tv"` 或 `platform: "vega"`）：Apple TV / Android TV / Fire TV 有专门交互与 Vega 细节。
   - Chromium / HarmonyOS / 折叠屏与高级驱动：处理网络条件重置、LogBox 消失、空 `describe` 树、`paste`/密钥、重装应用等边界。
3. **Schema 先行**：首次调用延迟加载的工具 schema（如 `gesture-custom`、`gesture-pinch`、`gesture-rotate`）前先加载 schema，避免数值参数被序列化成字符串。
4. **服务回收作用域**：按参考回收某台设备服务时，`stop-all-simulator-servers` 必须带 `devices: [...]` 限定范围。

## 关键约束

- 先 `list-devices` 再做任何目标假设；`kind`（device vs simulator）与 `runtimeKind`（tv 等）决定后续全部命令集。
- 真机信任、USB 隧道与签名属于设备所有权边界内的配置，不绕过系统信任或代码签名机制。
- 视觉回归、截图 diff、录屏与运行时权限设置见 [references/device-verification-playbook.md](../../references/device-verification-playbook.md)；云真机供应见 [cloud-device-farm-qa](../cloud-device-farm-qa/SKILL.md)。

## 交付清单

- [ ] 已执行 `list-devices` 并记录 `platform` / `kind` / `runtimeKind` / `foldable`
- [ ] 目标与流程匹配（真机≠模拟器、Mac≠iOS、TV≠手机）
- [ ] 延迟工具 schema 已在首次调用前加载
- [ ] 设备服务回收已按 `devices` 范围限定
