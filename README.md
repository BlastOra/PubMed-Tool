# PubMed GUI 自动爬取工具

## 1. 功能简介

- 自动爬取 PubMed 上指定关键词的文献信息
- 支持勾选需要爬取的字段：
  - 文章名 (Title)
  - 作者 (Authors)
  - 期刊 (Journal)
  - 影响因子 (Impact_Factor)
  - MI 值 (MI)
  - H 指数 (H指数)
  - 年文章数
  - 发布时间 (Publish_date)
  - 摘要 (Abstract)
  - 关键词 (Keywords)
- 支持无头模式（Headless）（目前不建议开启）
- 显示爬取进度条和实时日志
- 自动保存为 CSV 文件

---

## 2. 系统要求

- Windows 10 或以上
- Python 3.9
- Chrome 浏览器（或 Chromium）
- 网络可访问 PubMed

---

## 3. 安装方法（源代码方式）

1. 克隆/下载本项目
2. 安装依赖：

```bash
pip install pyqt6 selenium webdriver-manager
```