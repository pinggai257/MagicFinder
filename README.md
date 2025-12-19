# 🪄 MagicFinder (Local Intelligence Edition)

> **"零延迟、零隐私泄露：基于本地数据的可视化智能文件引擎，让文件管理像“驾驶舱”一样酷炫。"**

## 📖 项目简介 (Introduction)

**MagicFinder** 是一款基于 **Streamlit** 构建的下一代本地文件搜索与分析工具。

在 AI 大模型泛滥的今天，我们反其道而行之，致力于打造 **零延迟** 与 **隐私优先** 的极致体验。它利用 **Everything** 的毫秒级索引能力，结合 **Python** 的数据分析与可视化引擎，将原本枯燥的文件列表转化为直观的**数据仪表盘**。

无需上传数据，无需 API Key，**MagicFinder** 让你的本地文件管理既极速又智能。

## ✨ 核心亮点

### 🚀 1. 毫秒级极速搜索
*   深度集成 **Everything HTTP SDK**，搜索亿级文件仅需 0.01 秒。
*   支持 Everything 原生的高级搜索语法（正则、属性过滤等）。

### 📊 2. 数据可视化仪表盘
*   **不再只是列表**：搜索结果实时转化为动态图表。
*   **类型分布**：一眼看清是视频占地大，还是文档太多。
*   **存储热点**：自动分析 Top 10 占用空间的文件夹，辅助磁盘清理。

### 🤖 3. 本地智能摘要
*   内置本地 NLP 逻辑，自动生成“人话版”文件简报。
*   *示例：“🔍 扫描完毕：共找到 150 个文件。其中 MP4 视频最多。建议优先检查 Downloads 文件夹。”*

### 👁️ 4. 交互式侧边栏
*   **智能预设**：一键查找“最近文档”、“大体积视频”、“过期图片”。
*   **即时预览**：点击列表文件，侧边栏立即显示图片缩略图或代码片段，无需打开外部软件。


## 🛠️ 技术栈

*   **Frontend & UI**: Streamlit (Python)
*   **Backend Logic**: Python 3.9+, Pandas (数据清洗与聚合)
*   **Search Engine**: Everything (via Local HTTP Server)
*   **Visualization**: Plotly Express (动态交互图表)
*   **Architecture**: Local-First Architecture (无云端依赖)


## 💻 安装与运行

### 前置要求
1.  **安装 Everything**: 请确保电脑上安装了非精简版的 [Everything](https://www.voidtools.com/)。
2.  **开启 HTTP 服务 (关键步骤)**:
    *   打开 Everything -> `工具` -> `选项` -> `HTTP 服务器`。
    *   ✅ 勾选 **"启用 HTTP 服务器"**。
    *   ✅ 确认端口为 **80**。
    *   ✅ **清空** 用户名和密码（保持空白）。

### 运行步骤
1.  安装依赖：
    ```bash
    pip install streamlit pandas requests plotly
    ```
2.  启动应用：
    ```bash
    streamlit run app.py
    ```
3.  浏览器会自动打开 `http://localhost:8501`，开始体验！

## 🔮 未来规划

*   [ ] **操作闭环**：支持直接在界面中进行重命名、移动、删除文件。
*   [ ] **页面优化**：改变纯黑的呆板背景但会保持简约。
*   [ ] **多端适配**：开发 Electron 桌面版，脱离浏览器环境。

👨‍💻 团队 (Team)
Team Name:MagicFinder 
Member: 瓶盖257
---
Created with ❤️ for the 字节Trae武大黑客松.
