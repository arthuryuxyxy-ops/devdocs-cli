# DevDocs CLI 快速开始

## 安装

```bash
pip install devdocs-cli
```

## 初始化

```bash
ddocs init
```

## 添加文档

```bash
# 查看可用文档
ddocs add --list

# 添加 Python 文档
ddocs add python

# 添加 JavaScript 文档
ddocs add javascript
```

## 下载文档

```bash
ddocs download python
ddocs download javascript
```

## 搜索

```bash
# 全局搜索
ddocs search "json parse"

# 只在 Python 文档中搜索
ddocs search "json parse" --doc python
```

## 查看列表

```bash
ddocs list
```

## 删除文档

```bash
ddocs remove python
```
