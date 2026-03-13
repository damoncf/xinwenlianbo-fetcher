# Xinwenlianbo Fetcher Skill

抓取中央电视台新闻联播文字稿，使用 AI 生成深度分析报告，并通过邮件发送。

## 功能

- 📰 抓取指定日期的新闻联播文字稿
- 🤖 AI 生成完整分析报告（核心摘要、经济分析、投资建议）
- 📧 邮件推送分析报告
- ⏰ 支持定时任务（带重试机制）

## 使用方法

### 抓取昨天的新闻联播

```
请帮我抓取昨天的新闻联播并生成分析报告
```

### 抓取指定日期

```
请帮我抓取 2026-03-01 的新闻联播
```

### 设置定时任务

```
每天早上8点自动抓取新闻联播并发送邮件
```

## 配置要求

需要在 `config.json` 中配置：

1. **OpenRouter API Key** - 用于 AI 分析
2. **SMTP 配置** - 用于发送邮件
3. **收件人邮箱** - 接收分析报告

## 输出

- 文件保存：`~/works2/gov_xinwenlianbo/{YYYYMM}/{YYYYMMDD}_新闻联播摘要.md`
- 邮件发送：完整分析报告 + Markdown 附件

## 依赖

- Python 3.8+
- playwright
- requests
- nanobot cron（定时任务）

## 脚本位置

- Python 脚本：`fetch_xinwenlianbo.py`
- Shell 包装器：`fetch_xinwenlianbo_with_retry.sh`（带重试机制）