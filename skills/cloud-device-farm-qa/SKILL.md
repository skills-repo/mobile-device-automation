---
name: cloud-device-farm-qa
description: >-
  云真机与云端模拟器上的应用驱动与诊断：安装 APK、启动/终止并收集崩溃报告、
  点按输入、读取 UI 树、截图录屏、日志与 CPU/内存/电量分析、HAR 抓包与代理域名管控。
  触发词："云模拟器"、"limrun"、"logcat"、"HAR 抓包"、"崩溃报告"、"HAR"、"带宽整形"。
source:
  type: derived
  repo: limrun-inc/skills
  path: skills/limrun-android-emulator/SKILL.md
  version: 1.0.0
  updated: 2026-12-25
  url: https://github.com/limrun-inc/skills/blob/main/skills/limrun-android-emulator/SKILL.md
  upstream: https://skills.sh/limrun-inc/skills/limrun-android-emulator
  derives_from: "改编自 limrun-inc/skills（limrun-android-emulator 44995 / limrun-ios-simulator 49334 / limrun-detox-testing 49264 / limrun-maestro-testing 47348 installs，⭐3，2026-12-24 活跃，MIT）；本地化为云设备驱动与诊断的证据采集流程。"
metadata:
  author: skills-repo
  category: 移动设备自动化
  difficulty: 进阶
  version: 1.0.0
---

# 云设备 farm 驱动与诊断（Cloud Device Farm QA）

> 把 AI 变成「不依赖本地 Android SDK 也能跑真机诊断」的搭档：构建产物出来后，在云端模拟器上完成安装、交互、性能、日志与网络取证。

## 何时使用

- 本地无 Android SDK / 模拟器 / Android Studio，或需要在 Linux / Windows / macOS / 容器中驱动云端 Android 模拟器
- 已在构建阶段产出 APK，需要查看截图、执行点按、读取 UI 树、录制视频或终止应用并收集崩溃报告
- 需要读 logcat、检查 CPU / 内存 / 估算电量、注入麦克风音频、整形带宽
- 需要 HAR 抓包、经隧道使用 adb、代理流量与信任 CA、屏蔽域名或访问私有网络

## 核心流程

1. **职责切分**：本技能只管「驱动已构建的产物」，APK/AAB 构建归构建流程；不要把编译与设备驱动混在一个会话里排查。
2. **认证与 CLI 契约**：安装 CLI 后按平台文档登录或使用环境变量凭据；自动化输出优先 `--json`（有限命令输出单个 JSON，流/watch 输出换行分隔 JSON，诊断走 stderr），**即使 stdout 含 JSON 也必须检查进程退出码**，保留响应字段名与类型并容忍新增字段。
3. **设备驱动顺序**：安装 APK → 启动应用 → 点按/输入/读取 UI 树/截图/录屏 → 结束应用并收集崩溃报告；证据（截图、视频、日志、HAR、资源曲线）按任务归档。
4. **诊断分支**：日志与崩溃看 logcat，性能看 CPU/内存/电量，网络看 HAR/代理/域名屏蔽与私有网络连通性；仅在明确授权范围内使用隧道与代理。
5. **解绑语义**：`detach-emulator` 可将云端模拟器与构建沙箱解绑并停止自动安装，实例与已装应用仍保留；重复解绑幂等。

## 关键约束

- 云设备驱动不得混用本地模拟器、本地 Android SDK 或 Android Studio 作为隐含前提。
- 不把凭据写入命令历史、日志或截图说明；未在用户授权下不抓取含个人信息的真实账号流量。
- 网络代理与 HAR 取证仅用于自有应用与自有测试环境，不用于绕过第三方风控或窃取他人数据。
- 本地设备发现与真机/模拟器启动见 [simulator-emulator-provisioning](../simulator-emulator-provisioning/SKILL.md)；设备会话安全见 [references/device-safety-and-compliance.md](../../references/device-safety-and-compliance.md)。

## 交付清单

- [ ] 构建产物与设备驱动职责分离，CLI 登录态与退出码均已核验
- [ ] 交互路径、截图/录屏与 UI 树证据齐全
- [ ] 崩溃报告、logcat、CPU/内存/电量与网络 HAR 按问题分类归档
- [ ] 代理/CA/域名屏蔽操作均在授权测试范围内
