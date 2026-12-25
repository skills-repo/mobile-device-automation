---
name: mobile-device-automation
description: >-
  移动设备自动化与手机 GUI Agent 工程技能库：设备发现与模拟器/真机供应、统一设备层 `@refs` 闭环控制、
  视觉驱动无选择器移动端操作、云真机驱动与崩溃/性能/网络取证，并用确定性门禁守住同步闭环、步数预算与授权边界。
  触发词："移动设备自动化"、"手机 GUI Agent"、"agent-device"、"Midscene Android"、"模拟器启动"、"云真机"、"ADB 自动化"。
agent_created: true
metadata:
  version: 1.0.0
  category: 移动设备自动化
  difficulty: 进阶
  architecture: superpower
---

# 移动设备自动化工程师（Mobile Device Automation）

> 把 AI 变成「能安全操作真机、模拟器与云设备」的搭档：先按 `list-devices` 判目标形态，再选设备层或视觉闭环，最后用可复算的证据包收口。

本技能采用 **superpower 架构**：`SKILL.md` 只做路由，深层 playbook 放在 `references/` 中**按需加载**，细粒度能力放在 `skills/` 子技能，确定性任务交给 `scripts/`，可复用模板放在 `assets/`。

## 何时使用

- 需要让 Agent 驱动 iOS / Android / TV / HarmonyOS / Vega 上的应用完成导航、输入、截图与断言
- 需要基于快照 `@refs` 做可复现的增量交互，或在无 DOM / 无障碍标签的混合栈上做截图视觉操作
- 需要发现设备、启动 iOS 模拟器或 Android 模拟器、配置物理 iPhone 的 USB/CoreDevice 信任通道
- 需要在没有本地 Android SDK 的环境中驱动云模拟器，采集崩溃报告、logcat、CPU/内存/电量与 HAR
- 需要把多步跨屏手机任务交给自主 phone agent，并设定停止边界与人工接管通道
- 需要用确定性脚本校验任务清单、步数预算、授权边界与证据包完整性

## 能力索引（超级技能路由）

本技能采用渐进式加载（progressive disclosure）。`SKILL.md` 仅作路由，**按需**读取下列 `references/` 与 `skills/`：

| 任务 | 读取 / 调用 | 关键词（grep 线索） |
|------|------------|---------------------|
| 设备归属/形态决策树、平台×能力矩阵、工具分工与自主 phone agent 编排 | [references/device-target-matrix.md](references/device-target-matrix.md) | list-devices, kind, runtimeKind, 设备选型, phone agent, 停止边界 |
| 截图→分析→动作同步闭环、步数与重试预算、等待策略与失败分类 | [references/visual-loop-budget.md](references/visual-loop-budget.md) | 同步闭环, 步数预算, wait stable, --settle, 失败分类 |
| UI 流/视觉回归/权限/崩溃/性能/网络验证方式与证据矩阵 | [references/device-verification-playbook.md](references/device-verification-playbook.md) | 截图 diff, 视觉回归, 权限弹窗, logcat, HAR, 证据矩阵 |
| 授权边界、凭据与隐私、反检测/风控红线、云设备取证范围 | [references/device-safety-and-compliance.md](references/device-safety-and-compliance.md) | 授权, 停止边界, 2FA, 反检测红线, 脱敏, 云设备 |
| 统一设备层 `@refs` 闭环、跨端包管理与会话回收 | [skills/device-layer-control/SKILL.md](skills/device-layer-control/SKILL.md) | agent-device, @refs, --settle, install, reinstall, close, --shutdown |
| 纯视觉截图驱动的 Android / iOS 自动化 | [skills/vision-driven-mobile-automation/SKILL.md](skills/vision-driven-mobile-automation/SKILL.md) | Midscene, @midscene/android, 视觉驱动, 无选择器, act, assert |
| 设备发现、模拟器/模拟器启动、真机信任与特殊目标供应 | [skills/simulator-emulator-provisioning/SKILL.md](skills/simulator-emulator-provisioning/SKILL.md) | list-devices, AVD, CoreDevice, kind, runtimeKind, 折叠屏, TV |
| 云真机驱动、崩溃/日志/性能/网络取证与解绑 | [skills/cloud-device-farm-qa/SKILL.md](skills/cloud-device-farm-qa/SKILL.md) | 云模拟器, limrun, logcat, HAR, 带宽整形, detach-emulator |

> 路由规则：先判「目标形态 / 交互信号 / 设备归属」三问（见 [references/device-target-matrix.md](references/device-target-matrix.md)）；做选型与权衡读 `references/`，落地具体动作直接调 `skills/`，字段与预算校验交给 `scripts/`。

## 内置脚本

- [scripts/device_task_gate.py](scripts/device_task_gate.py) — `--input <manifest> --strict --json`，校验目标形态与工具路线一致性、同步闭环纪律、步数/重试预算、授权边界与凭据泄露
- [scripts/evidence_bundle_gate.py](scripts/evidence_bundle_gate.py) — `--input <bundle> --strict --json`，校验类别证据矩阵、退出码、设备与时间戳标识、断言结果、授权与脱敏

运行示例：

```bash
python3 scripts/device_task_gate.py --input assets/device-task-manifest.example.json --strict --json
python3 scripts/device_task_gate.py --selfcheck --json
python3 scripts/evidence_bundle_gate.py --input assets/evidence-bundle.example.json --strict --json
python3 scripts/evidence_bundle_gate.py --selfcheck --json
```

## 模板资源

- [assets/device-task-manifest.example.json](assets/device-task-manifest.example.json) — 设备任务清单就绪输入模板
- [assets/evidence-bundle.example.json](assets/evidence-bundle.example.json) — 证据包就绪输入模板
- [assets/device-checklist.md](assets/device-checklist.md) — 任务授权、路线纪律与证据收口检查清单

## 核心原则（始终遵循）

1. **先发现后动作**：先 `list-devices` 读取 `platform` / `kind` / `runtimeKind` / `foldable`，禁止把真机流程用于模拟器或把云端流程假设为本地 SDK。
2. **同步单条闭环**：视觉驱动绝不后台运行、绝不串联命令；动作后读截图/diff，用 `wait stable` / `--settle` 替代 `sleep`。
3. **只读断言**：断言只用 `wait text "..."` / `is` / `get` / `find text "..." exists`，裸 `find` 会触发点击。
4. **证据可复算**：截图、UI 树、日志、HAR、崩溃报告与退出码、设备标识、时间戳绑定，归档前通过证据包门禁。
5. **渐进式加载**：先读路由表与对应 `references/`，再动手；不凭记忆猜设备命令、schema 或环境变量。
6. **明确边界与安全底线**：不可逆动作先确认停止边界；不做反检测、风控对抗、群控或凭据入对话；策略拒绝即停，不寻找绕过路径。

## 与其他技能协作

- iOS / Flutter / React Native 应用开发、设备矩阵真机 QA 与商店发布 → `skills-repo/mobile-developer`
- 浏览器自动化与 Web E2E → `skills-repo/ai-fullstack-engineer`；软件测试方法论 → `skills-repo/software-tester`
- 商店增长、ASO 与订阅变现 → `skills-repo/app-growth-monetization`
- 隐私合规与安全审计 → `skills-repo/security-guardian`
