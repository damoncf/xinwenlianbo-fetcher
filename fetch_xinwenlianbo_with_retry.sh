#!/bin/bash
# 新闻联播抓取脚本（带重试机制）
# 每小时重试一次，最多5次

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="$HOME/.nanobot/workspace/logs"
PYTHON_SCRIPT="$SCRIPT_DIR/fetch_xinwenlianbo.py"
LOG_FILE="$LOG_DIR/xinwenlianbo_$(date +%Y%m%d).log"

# 创建日志目录
mkdir -p "$LOG_DIR"

# 记录日志
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

# 执行抓取
run_fetch() {
    log "开始执行新闻联播抓取任务..."
    
    # 查找 Python
    if [ -f "$HOME/works2/nanobot/.venv/bin/python3" ]; then
        PYTHON="$HOME/works2/nanobot/.venv/bin/python3"
    elif command -v python3 &> /dev/null; then
        PYTHON="python3"
    else
        log "❌ 未找到 Python"
        return 1
    fi
    
    # 执行脚本
    cd "$SCRIPT_DIR"
    $PYTHON "$PYTHON_SCRIPT" "$@" >> "$LOG_FILE" 2>&1
    return $?
}

# 主逻辑
log "========== 新闻联播抓取任务启动 =========="

# 第一次尝试
if run_fetch "$@"; then
    log "✅ 任务成功完成！"
    exit 0
else
    log "❌ 第1次尝试失败，将在1小时后重试..."
fi

# 如果失败，设置后续重试（每小时一次，共4次）
for i in {2..5}; do
    # 等待1小时
    sleep 3600
    
    log "开始第${i}次尝试..."
    if run_fetch "$@"; then
        log "✅ 第${i}次尝试成功！"
        exit 0
    else
        log "❌ 第${i}次尝试失败..."
    fi
done

log "❌ 已尝试5次，全部失败。任务终止。"
exit 1
