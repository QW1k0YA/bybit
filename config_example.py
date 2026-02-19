# config_example.py - 交易系统配置示例
# 复制此文件为 config.py 并修改参数，然后在 main_scheduled.py 中引入

# ==================== API 配置 ====================
API_KEY = "你的Bybit_API_KEY"
API_SECRET = "你的Bybit_API_SECRET"
USE_TESTNET = True  # True=测试网，False=真实网

# ==================== 交易参数 ====================
# 交易对
SYMBOL = "ETHUSDT"  # 可选：BTCUSDT, ETHUSDT, SOLUSDT 等

# 交易数量
TRADE_QTY = "0.03"  # ETH 数量

# 杠杆倍数配置
LEVERAGE = 5  # 推荐：3-10（测试网）
# 杠杆倍数建议：
# - 保守型（低风险）：3x   （需33%保证金）
# - 平衡型（中风险）：5x   （需20%保证金） ✅ 推荐
# - 激进型（高风险）：10x  （需10%保证金）

# ==================== 定时参数 ====================
# 交易检查间隔（秒）
TRADE_INTERVAL = 60  # 选项：
# - 300 (5分钟)：适合短期策略
# - 900 (15分钟)：适合中期策略
# - 3600 (1小时)：适合日线策略 ✅ 推荐
# - 86400 (1天)：适合长期策略

# 运行时长（秒），None = 无限运行
RUN_DURATION = None
# 示例：
# RUN_DURATION = 3600  # 运行1小时后自动停止
# RUN_DURATION = 86400 # 运行24小时后自动停止

# ==================== 策略参数 ====================
# 均线周期
SHORT_WINDOW = 10   # 短期均线周期（小时）
LONG_WINDOW = 50    # 长期均线周期（小时）

# ==================== 日志参数 ====================
LOG_LEVEL = "INFO"  # 选项：DEBUG, INFO, WARNING, ERROR
LOG_DIR = "logs"    # 日志文件保存目录
LOG_CONSOLE = True  # 是否在控制台输出日志

# ==================== 风险管理参数 ====================
# 最大持仓数量
MAX_POSITION_QTY = "0.1"  # 单个方向最多持有0.1个ETH

# 止损百分比（可选）
STOP_LOSS_PCT = 5.0  # 亏损5%时自动平仓

# 止盈百分比（可选）
TAKE_PROFIT_PCT = 10.0  # 盈利10%时自动平仓

# ==================== 使用示例 ====================
"""
# 在 main_scheduled.py 中导入配置：
from config import *

schedule_trading(
    trade_interval=TRADE_INTERVAL,
    leverage=LEVERAGE,
    run_duration=RUN_DURATION
)
"""
