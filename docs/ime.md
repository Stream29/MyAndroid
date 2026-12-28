# Android 移动端输入法、端侧补全与语音输入

移动端以 Fcitx5 for Android + Rime 为基础，覆盖中文（雾凇拼音）、日语（Kagiroi）、Rime OSS 用户数据同步（RimeSync + RSAF）、端侧本地 LLM 内联补全（`org.fcitx.fcitx5.android.plugin.llm_completion`）与语音输入（[DashVoice](../DashVoice/)）。

## 文字输入与 Rime OSS 同步

- 输入法框架：Fcitx5 for Android
  - 中文：Rime 插件 + 雾凇拼音
  - 日语：同一 Rime 实例中的 Kagiroi 方案
  - 英文：Fcitx 英文键盘布局
- Rime 同步目录：`/storage/emulated/0/Android/data/org.fcitx.fcitx5.android/files/data/rime/sync`
- 同步链路：**RimeSync** + **RSAF**（内置 `rclone` 暴露阿里云 OSS Bucket `rime-data` 为 SAF 文档提供者）：
  - 各设备使用独立 `installation_id` 分目录同步 `sync/<installation_id>/`，避免并发写冲突。
  - 移动端手动触发 RimeSync 与 Fcitx Rime 用户数据同步/配置重载。

## 移动端本地 LLM 内联补全（`fcitx5-llm-completion`）

- 源码位置：主仓库 [`../../MyUbuntu/fcitx5-llm-completion/`](../../MyUbuntu/fcitx5-llm-completion/)（与桌面端共用同一份 C++20 `fcitx5_llm_core`，通过 Android NDK 编译 `arm64-v8a` `ARM64-SDOT-INT8` / MediaTek Neuron `.dla` 后端并打包为独立 Fcitx5 插件 APK）。
- 管理工具：[`../bin/fcitx5-llm-android`](../bin/fcitx5-llm-android)（支持有线 USB 与无线 TLS ADB，自动探测 `org.fcitx.fcitx5.android` 的动态 `UID:GID`）：
  - 查看当前插件版本、进程、权限属主与模型状态：`fcitx5-llm-android status`
  - 构建并安装插件 APK（自动匹配 JDK 17 以满足 Android SDK 36 `jlink` 要求；首次交叉编译前可用 `fcitx5-llm-ctl bootstrap-sdk --android-only --android-serial <SERIAL>` 提取 `fcitx5-android-sdk`）：
    ```bash
    fcitx5-llm-android install-apk --build
    ```
  - 原子部署移动端 INT8 模型包（自动备份旧模型至设备侧 `backup-before-deploy/`，在 `vocab_size` 或 `n_embd` 变更时清理旧 `online_adapter.bin`，保留 `predictions.jsonl*`，修正 `<uid>:<gid>` 与 `0700`/`0600` 权限后重启输入法并校验 `logcat`）：
    ```bash
    fcitx5-llm-android deploy-model <mobile_bundle_dir>
    ```
  - 拉取手机端 `predictions.jsonl*` 与 Rime `*.userdb.txt` / `custom_phrase*.txt` 到本地已忽略的 `.local/` `0700` 目录（内置校验拒绝写入任何受跟踪目录）：
    ```bash
    fcitx5-llm-android pull-logs
    ```
  - 一键回滚至上一次设备侧备份：`fcitx5-llm-android rollback`
- 运行模式：
  - **Collector-Only 模式**：设备侧未放置 `models/unicode-37m-rwkv8` 时零推理内存占用，仅脱敏记录非密码框交互事件流。
  - **本地推理 + 实时在线微调模式**：当前部署移动端 SLC 缓存甜点模型 `rwkv7-utf8-v4-L12D1024-int8`（`L=12, D=1024, H=16`，约 `135.2M` 参数 / `132.9 MB` `ARM64-SDOT-INT8`，插件界面与工具栏统一使用英文 `Inline Completion: ON / OFF`），支持流式候选栏首字速弹、精确分块点按采纳（连续字母 `[A-Za-z]+` 成词、连续数字 `[0-9]+` 成块、空格与符号及中文逐字符单拆，空格在候选栏以 `␣` 显式可视化）与自动续生，密码框与密码管理器包名自动拦截。

## 移动端语音输入（DashVoice）

- 源码子模块：[`../DashVoice/`](../DashVoice/)（`git@github.com:Stream29/DashVoice.git`，包名 `io.github.stream29.dashvoice`）。
- 实现栈：Kotlin、Jetpack Compose、Android `RecognitionService`、独立 `InputMethodService`、Room、协程/Flow、`kotlinx.serialization`。
- 识别服务：阿里云百炼 `qwen3-asr-flash-realtime`（API Key 与 Base URL 保存在本地 Room 数据库，不入库）。

## 相关开源组件

| 组件 | 用途 | 源码 |
| --- | --- | --- |
| Fcitx5 for Android | Android 输入法框架 | [fcitx5-android/fcitx5-android](https://github.com/fcitx5-android/fcitx5-android) |
| fcitx5-llm-completion | 双端纯 C++20 NPU/ARM64 内联补全插件 | [Stream29/fcitx5-llm-completion](https://github.com/Stream29/fcitx5-llm-completion) |
| librime | Rime 输入法引擎 | [rime/librime](https://github.com/rime/librime) |
| 雾凇拼音 | 中文方案和词库 | [iDvel/rime-ice](https://github.com/iDvel/rime-ice) |
| Kagiroi | Rime 日语方案 | [rimeinn/rime-kagiroi](https://github.com/rimeinn/rime-kagiroi) |
| RSAF | Android rclone SAF 提供者 | [chenxiaolong/RSAF](https://github.com/chenxiaolong/RSAF) |
| RimeSync | Android SAF 同步桥 | [zuiwuchang/android-rimesync](https://github.com/zuiwuchang/android-rimesync) |
| DashVoice | Android 端语音输入 | [Stream29/DashVoice](https://github.com/Stream29/DashVoice) |
