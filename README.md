# 刘晓艳行动 v58 — 自建 iOS 构建

本仓库不含游戏资源本体，只放构建工具与 GitHub Actions 工作流：
每次构建时现场下载官方 Android v58 安装包与 Godot 4.5.1，把 APK 里的游戏数据重打包成标准 PCK，
再用 Godot 4.5.1 官方 iOS 导出模板拼出 Xcode 工程并编译成未签名 IPA。

## 直接安装

**Android**：到 Releases 下载 `LiuxiaoyanAction-v58-Android-Native.apk`（官方原版 v58，SHA-256 与官方一致），
手机允许「安装未知应用」后安装。

**iOS**：到 Releases 下载 `LiuxiaoyanAction-v58-unsigned.ipa`（未签名）。
未签名 IPA 装不进未越狱的 iPhone，需要用 Apple 签名，任选其一：

- Windows 电脑 + [Sideloadly](https://sideloadly.io/)：插上 iPhone，把 IPA 拖进去，用 Apple ID 签名安装
  （免费 Apple ID 证书 7 天有效，需在 iPhone「设置 → 通用 → VPN与设备管理」里信任描述文件）；
- AltStore；
- 想做到「别人手机收到就能装」：需要 Apple Developer Program 签名后走 TestFlight / App Store / Ad Hoc，
  把证书与描述文件配到本仓库的 Actions Secrets 即可在构建时签名。

## 构建（GitHub Actions）

Actions → `build-ios-unsigned` → Run workflow → 完成后下载 artifact `LiuxiaoyanAction-v58-unsigned-ipa`。

工作流在 `macos-14` runner 上执行：

1. 下载 Godot 4.5.1 macOS 编辑器 + 4.5.1 导出模板（解出 `templates/ios.zip`）；
2. 下载官方 Android v58 APK，`tools/extract_apk.py` 解出 `assets/` 里的 Godot 运行期数据；
3. `tools/pack_game.gd` 用同版本引擎重打包 `LiuxiaoyanAction-v58.pck`；
4. `tools/make_ios_project.py` 按官方 iOS 导出插件的占位符规则生成 Xcode 工程
   （release 引擎 xcframework、MoltenVK、Info.plist、用 APK 图标合成的 AppIcon）；
5. `xcodebuild` 编译未签名 `.app`，打包成 `Payload/` 结构的 `.ipa`。

## 本机已验证的部分

- APK v58：132,686,255 字节，SHA-256 `da9c97af…964cb` 与官方一致；引擎为 Godot 4.5.1.stable（GL Compatibility）；
- 解出 7741 个运行期文件（111,901,501 字节）；
- 重打包 PCK 112,651,288 字节（PCK 格式 v3）；
- 本机用 Godot 4.5.1 无头 `--main-pack` 启动：`boot.scn → boot_loader.gdc → main.scn → delta_ui.gdc`，无脚本报错；
- 生成的 Xcode 工程：plist/XML/JSON 全部可解析，pbxproj 括号配对，占位符无残留。

未在本机实测的部分：`xcodebuild` 编译链接（本机是 Windows，没有 Xcode）；iPhone 真机安装与签名。
