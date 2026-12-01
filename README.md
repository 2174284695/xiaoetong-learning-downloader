# 小鹅通课程本地下载器

本机图形程序：在浏览器中登录小鹅通，读取账号下的课程，选择具体课时后保存可访问的视频或电子书图片。仅用于保存你有权下载的内容；请遵守课程授权和平台条款。

## 直接下载

从 [最新桌面预览版](https://github.com/2174284695/xiaoetong-learning-downloader/releases/tag/v0.3.0-preview) 下载对应系统的 ZIP，解压后运行：

- macOS Apple Silicon：`XiaoetongDownloader.app`。已在 Mac 上完成实际课程下载验证。请使用 v0.1.1-preview 或更新版本；v0.1.0-preview 的 Mac 应用包存在签名失效问题。由于尚未经过 Apple 公证，首次打开可能需要在“系统设置 → 隐私与安全性”中选择“仍要打开”。
- Windows x64：`XiaoetongDownloader.exe`。安装包已在 Windows runner 上通过内置浏览器和 ffmpeg 自检，课程登录和下载仍待 Windows 用户实测。
- 轻量版：选择文件名包含 `Lite` 的 ZIP，Mac 运行 `XiaoetongDownloaderLite.app`，Windows 运行 `XiaoetongDownloaderLite.exe`。

提供两种安装包：完整版内置 Chromium；轻量版使用电脑上已安装的 Google Chrome 或 Microsoft Edge。两版都包含 Python、Playwright 和 ffmpeg，无需另外安装 Python。程序未做开发者签名，首次打开可能出现系统安全提示。

轻量版优先选择默认浏览器（仅当默认浏览器是 Chrome 或 Edge）。如果默认浏览器是 Safari 或其他浏览器，轻量版会使用电脑上的 Chrome 或 Edge，并以独立登录窗口运行。Safari 不能通过当前的 Playwright 流程直接接管；若没有 Chrome 或 Edge，请使用完整版。轻量版因依赖系统浏览器及其版本，兼容性低于完整版。

完整离线包包含 Chromium 浏览器、Playwright、Python 与 ffmpeg，因此体积为数百 MB。轻量版省去内置 Chromium，但 Playwright、Python 与 ffmpeg 仍占空间。v0.2.1 已移除重复的无界面 Chromium。

## 已验证功能

- 浏览器登录后读取课程列表。
- 读取大专栏下的视频、电子书课时。
- 将视频保存为 MP4，将电子书按页保存为原始分辨率图片。
- 数学课程第一节的完整 MP4 和英语电子书的 5 张图片已在 macOS 上实际下载验证。

## 源码运行

```bash
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m playwright install chromium
python gui.py
```

启动后点击“打开浏览器登录”，在浏览器完成登录后点击“我已登录，读取课程”。选择课程后会自动读取章节，勾选要保存的内容并点击“开始下载”。浏览器登录状态保存在本机 `.browser_session/`；下载文件保存在 `download/`。这些目录已被 Git 忽略。

后续功能与跨平台验证安排见 [开发方案](DEVELOPMENT_PLAN.md)。

本项目为独立实现。早期需求探索曾参考 [miaoyc666/xiaoetong-video-downloader](https://github.com/miaoyc666/xiaoetong-video-downloader)，但本仓库不包含该项目的源代码。课程网站的接口可能变化，未验证的课程类型可能需要适配。

## 桌面安装包

构建脚本会把 Python、Chromium 和 ffmpeg 一起打进安装包。macOS 在 Mac 上构建，Windows 在 Windows 上构建：

```bash
pip install -r requirements.txt -r requirements-build.txt
python scripts/build_app.py
python scripts/build_app.py --variant lite
```

生成的 ZIP 位于 `dist/`。macOS 解压后打开 `XiaoetongDownloader.app`；Windows 解压后运行 `XiaoetongDownloader.exe`。macOS 安装包已在本机运行及自检；Windows 安装包需要在 Windows 上构建与验证。当前安装包没有开发者签名，首次打开时可能显示系统安全提示。下载内容与登录状态只保存在用户本机目录。
