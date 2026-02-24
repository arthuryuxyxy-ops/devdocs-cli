# DevDocs CLI 🗂️

> 本地开发者文档管理工具 - 离线也能查文档

[![MIT License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9+-blue.svg)](pyproject.toml)
[![Stars](https://img.shields.io/github/stars/arthuryuxyxy-ops/devdocs-cli)](https://github.com/arthuryuxyxy-ops/devdocs-cli)

## 🎯 一句话价值主张

**让开发者离线也能快速搜索技术文档**

解决文档散落各处、无法离线查询、网络差时效率低的痛点。

## ✨ 核心功能

- 📥 **文档下载** - 一键下载官方文档到本地
- 🔍 **快速搜索** - 毫秒级全文搜索
- 🌐 **离线可用** - 无网也能查文档
- 📱 **多格式支持** - Markdown、HTML、PDF
- ⚡ **极简 CLI** - 键盘操作，高效快捷

## 🚀 快速开始

```bash
# 安装
pip install devdocs-cli

# 初始化
ddocs init

# 下载文档
ddocs add python
ddocs add javascript
ddocs add react

# 搜索
ddocs search "how to parse json"

# 查看文档
ddocs open python json
```

## 📊 对比现有方案

| 功能 | DevDocs CLI | Dash | Fast.io |
|------|-------------|------|---------|
| 开源免费 | ✅ | ❌ $20+ | ❌ |
| 离线支持 | ✅ | ✅ | ❌ |
| CLI 操作 | ✅ | ❌ | ❌ |
| 自定义源 | ✅ | ❌ | ❌ |

## 📖 文档

- [快速开始](docs/getting-started.md)
- [命令参考](docs/commands.md)
- [常见问题](docs/faq.md)

## 💖 支持

- ⭐ Star 本项目
- 🐛 提交 Issue
- 💳 [GitHub Sponsors](https://github.com/sponsors/arthuryuxyxy-ops)

---

**许可证**: MIT License
