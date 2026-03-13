#!/usr/bin/env python3
"""
抓取新闻联播文字稿并生成完整分析报告
"""
import os
import sys
import json
import argparse
from datetime import datetime, timedelta
from pathlib import Path
from playwright.sync_api import sync_playwright
import time
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import requests

# 配置文件路径
SCRIPT_DIR = Path(__file__).parent
CONFIG_FILE = SCRIPT_DIR / "config.json"

def load_config():
    """加载配置文件"""
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    else:
        print(f"⚠️ 配置文件不存在: {CONFIG_FILE}")
        print(f"请复制 config.example.json 为 config.json 并填入配置")
        return None

def fetch_xinwenlianbo(date_str):
    """
    抓取指定日期的新闻联播内容
    date_str: YYYY-MM-DD 格式
    返回: (success, content, url)
    """
    url = f"https://cn.govopendata.com/xinwenlianbo/{date_str.replace('-', '')}/"
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            # 访问详细页面
            page.goto(url, wait_until="domcontentloaded", timeout=60000)
            time.sleep(3)
            
            # 获取页面内容
            content = page.inner_text("body")
            browser.close()
            
            # 检查是否有实际内容（不只是导航栏）
            if len(content) > 500 and "新闻联播" in content:
                return True, content, url
            else:
                return False, None, url
                
    except Exception as e:
        print(f"抓取失败: {e}")
        return False, None, url

def generate_summary_with_ai(content, date_str, url, config):
    """
    使用 AI 生成完整的分析报告
    """
    api_key = config.get("openrouter_api_key")
    model = config.get("openrouter_model", "anthropic/claude-sonnet-4")
    
    if not api_key:
        print("⚠️ 未配置 OpenRouter API Key，使用简单摘要模式")
        return generate_simple_summary(content, date_str, url)
    
    prompt = f"""请分析以下 {date_str} 新闻联播的文字稿，生成一份完整的分析报告。

要求：
1. **核心内容摘要**：提取主要新闻，分类整理（政治、经济、科技、民生等），每条新闻用简洁的语言概括要点
2. **国内经济运行情况**：
   - 宏观政策（财政政策、货币政策、产业政策等）
   - 经济数据与亮点（贸易、投资、消费、产业发展等具体数据）
   - 产业发展动态
3. **投资建议**：
   - 重点关注领域（至少5个，包括投资逻辑）
   - 风险提示
   - 投资策略建议（短期、中期、长期）

格式要求：
- 使用 Markdown 格式
- 标题层级清晰
- 数据要准确引用
- 分析要有深度和洞察力

原文链接：{url}

---

新闻联播文字稿：

{content[:15000]}

---

请生成完整的分析报告（只输出报告内容，不要包含"好的"、"我来分析"等开场白）：
"""

    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": model,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "max_tokens": 8192,
                "temperature": 0.1
            },
            timeout=300
        )
        
        if response.status_code == 200:
            result = response.json()
            ai_response = result['choices'][0]['message']['content']
            
            # 构建完整报告
            report = f"""# {date_str} 新闻联播摘要

**原文链接：** {url}

---

{ai_response}

---

**数据来源：** 中央电视台新闻联播  
**整理时间：** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**原文链接：** {url}
"""
            return report
        else:
            print(f"AI API 调用失败: {response.status_code} - {response.text}")
            return generate_simple_summary(content, date_str, url)
            
    except Exception as e:
        print(f"AI 调用异常: {e}")
        return generate_simple_summary(content, date_str, url)

def generate_simple_summary(content, date_str, url):
    """
    生成简单摘要（备用方案）
    """
    lines = content.split('\n')
    titles = [line.strip() for line in lines if line.strip() and len(line.strip()) > 10 and len(line.strip()) < 100]
    
    summary = f"""# {date_str} 新闻联播摘要

**原文链接：** {url}

---

## 核心内容摘要

"""
    
    for i, title in enumerate(titles[:15], 1):
        if not any(skip in title for skip in ['跳转', 'govopendata', '搜索', '上一天', '下一天', '首页']):
            summary += f"{i}. {title}\n"
    
    summary += f"""

---

## 说明

本摘要由自动化脚本生成。完整分析请查看原文。

**原文链接：** {url}

**生成时间：** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
    
    return summary

def save_summary(summary, date_str, config):
    """
    保存摘要到文件
    """
    # 从配置获取输出目录
    base_dir = config.get("output", {}).get("base_dir", "~/works2/gov_xinwenlianbo")
    output_dir = Path(base_dir).expanduser() / date_str[:7].replace('-', '')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 保存文件
    filename = f"{date_str.replace('-', '')}_新闻联播摘要.md"
    filepath = output_dir / filename
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(summary)
    
    return str(filepath)

def send_email(summary, filepath, date_str, config):
    """
    发送邮件
    """
    smtp_config = config.get("smtp", {})
    email_config = config.get("email", {})
    
    if not smtp_config or not email_config:
        print("⚠️ 未配置邮件发送，跳过邮件发送")
        return False
    
    try:
        # 创建邮件
        msg = MIMEMultipart()
        msg['From'] = email_config.get("from", "")
        msg['To'] = email_config.get("to", "")
        msg['Subject'] = f'【新闻联播摘要】{date_str} 核心内容与投资建议'
        
        # 添加正文
        body = f"""您好！

附件是 {date_str} 新闻联播的完整分析报告，包括：

1. 核心内容摘要（主要新闻分类整理）
2. 国内经济运行情况（宏观政策、经济数据、产业发展）
3. 投资建议（重点关注领域、风险提示、投资策略）

原文链接：https://cn.govopendata.com/xinwenlianbo/{date_str.replace('-', '')}/

---
以下是完整分析报告：

{summary}
"""
        
        msg.attach(MIMEText(body, 'plain', 'utf-8'))
        
        # 添加附件
        with open(filepath, 'rb') as f:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header('Content-Disposition', f'attachment; filename="{os.path.basename(filepath)}"')
            msg.attach(part)
        
        # 发送邮件
        if smtp_config.get("use_ssl", True):
            server = smtplib.SMTP_SSL(smtp_config["host"], smtp_config["port"], timeout=30)
        else:
            server = smtplib.SMTP(smtp_config["host"], smtp_config["port"], timeout=30)
            server.starttls()
        
        server.login(smtp_config["username"], smtp_config["password"])
        server.send_message(msg)
        server.quit()
        
        print(f"✅ 邮件发送成功！")
        return True
        
    except Exception as e:
        print(f"❌ 邮件发送失败: {e}")
        return False

def main():
    """
    主函数
    """
    # 解析命令行参数
    parser = argparse.ArgumentParser(description='抓取新闻联播并生成分析报告')
    parser.add_argument('--date', type=str, help='指定日期 (YYYY-MM-DD)，默认为昨天')
    args = parser.parse_args()
    
    # 加载配置
    config = load_config()
    if not config:
        sys.exit(1)
    
    # 获取日期
    if args.date:
        target_date = args.date
    else:
        target_date = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
    
    print(f"开始抓取 {target_date} 的新闻联播...")
    
    # 抓取内容
    success, content, url = fetch_xinwenlianbo(target_date)
    
    if not success:
        print(f"❌ 抓取失败，内容尚未发布或网络错误")
        sys.exit(1)
    
    print(f"✅ 抓取成功！")
    
    # 生成完整分析报告
    print(f"生成完整分析报告（使用 AI）...")
    summary = generate_summary_with_ai(content, target_date, url, config)
    
    # 保存文件
    print(f"保存文件...")
    filepath = save_summary(summary, target_date, config)
    print(f"✅ 文件已保存到: {filepath}")
    
    # 发送邮件
    print(f"发送邮件...")
    send_email(summary, filepath, target_date, config)
    
    print(f"✅ 任务完成！")

if __name__ == "__main__":
    main()
