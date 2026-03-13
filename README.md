# 新闻联播抓取与分析工具

自动抓取中央电视台新闻联播文字稿，使用 AI 生成深度分析报告，并通过邮件发送。

## 功能特点

- 📰 **自动抓取**：从 cn.govopendata.com 获取新闻联播文字稿
- 🤖 **AI 分析**：使用 Claude AI 生成完整分析报告
  - 核心内容摘要（政治、经济、科技、民生分类）
  - 国内经济运行情况（宏观政策、经济数据、产业发展）
  - 投资建议（重点关注领域、风险提示、投资策略）
- 📧 **邮件推送**：自动发送分析报告到指定邮箱
- ⏰ **定时任务**：支持 cron 定时执行，带重试机制

## 安装

### 依赖

```bash
# Python 依赖
pip install playwright requests

# 安装 Playwright 浏览器
playwright install chromium
```

### 配置

1. 复制配置文件模板：
```bash
cp config.example.json config.json
```

2. 编辑 `config.json`，填入你的配置：
```json
{
  "openrouter_api_key": "your-openrouter-api-key",
  "smtp": {
    "host": "smtp.example.com",
    "port": 465,
    "username": "your-email@example.com",
    "password": "your-password",
    "use_ssl": true
  },
  "email": {
    "from": "sender@example.com",
    "to": "recipient@example.com"
  }
}
```

## 使用方法

### 手动执行

```bash
# 抓取昨天的新闻联播
python fetch_xinwenlianbo.py

# 抓取指定日期
python fetch_xinwenlianbo.py --date 2026-03-01
```

### 定时任务

使用提供的 shell 脚本（带重试机制）：

```bash
# 添加到 crontab（每天早上8点执行）
0 8 * * * /path/to/fetch_xinwenlianbo_with_retry.sh
```

## 输出示例

报告保存路径：`~/works2/gov_xinwenlianbo/{YYYYMM}/{YYYYMMDD}_新闻联播摘要.md`

报告结构：
```markdown
# 2026-03-12 新闻联播摘要

## 核心内容摘要
- 政治：...
- 经济：...
- 科技：...
- 民生：...

## 国内经济运行情况
### 宏观政策
### 经济数据与亮点
### 产业发展动态

## 投资建议
### 重点关注领域
### 风险提示
### 投资策略建议
```

## Nanobot Skill

本项目可作为 Nanobot skill 使用。将 `SKILL.md` 放入 `~/.nanobot/workspace/skills/xinwenlianbo-fetcher/` 目录即可。

## 数据来源

- 新闻联播文字稿：[cn.govopendata.com](https://cn.govopendata.com/xinwenlianbo/)
- AI 分析：OpenRouter API (Claude Sonnet 4)

## 许可证

MIT License

## 免责声明

本工具仅供个人学习和研究使用。新闻联播内容版权归中央电视台所有。