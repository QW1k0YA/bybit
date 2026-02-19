# main.py - 合约交易入口（单次执行版）
import logging
from datetime import datetime
from api import BybitTestnetClient
from strategies import SimpleMovingAverageStrategyContract  # 注意导入合约版

API_KEY = "WariAYhxOEtKUiVYrK"
API_SECRET = "tgTUGfiaEXfVjd86xeYer4jBHFe8eWA5kjuH"

# 日志配置
LEVERAGE = 5  # 杠杆倍数

def setup_logger():
    """设置日志系统"""
    logger = logging.getLogger('SingleTrading')
    logger.setLevel(logging.DEBUG)
    
    # 创建 logs 文件夹
    import os
    os.makedirs("logs", exist_ok=True)
    
    # 文件处理器
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = f"logs/single_trade_{timestamp}.log"
    
    fh = logging.FileHandler(log_file, encoding='utf-8')
    fh.setLevel(logging.DEBUG)
    
    # 控制台处理器
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    
    # 格式化
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    fh.setFormatter(formatter)
    ch.setFormatter(formatter)
    
    logger.addHandler(fh)
    logger.addHandler(ch)
    
    return logger, log_file

def main():
    logger, log_file = setup_logger()
    
    logger.info("=" * 60)
    logger.info("Bybit Testnet 合约量化交易系统")
    logger.info("=" * 60)
    logger.info(f"杠杆倍数: {LEVERAGE}x")
    logger.info(f"日志文件: {log_file}")
    logger.info("=" * 60 + "\n")
    
    client = BybitTestnetClient(API_KEY, API_SECRET, use_testnet=True)
    
    logger.info("[1] 连接测试...")
    if client.test_connection().get("status") == "ok":
        logger.info("✓ 连接成功")
    else:
        logger.error("✗ 连接失败")
        return
    
    logger.info("\n[2] 查询 USDT 余额...")
    account = client.get_account()
    for b in account.get("balances", []):
        if b["asset"] == "USDT":
            usdt_balance = float(b['free'])
            logger.info(f"💰 USDT 余额: {usdt_balance:.2f}")
            logger.info(f"💡 最多可开约 {usdt_balance/LEVERAGE:.2f} USDT 保证金的仓位 ({LEVERAGE}x杠杆)")
            break
    
    logger.info(f"\n[3] 设置杠杆倍数: {LEVERAGE}x...")
    result = client.set_leverage("ETHUSDT", LEVERAGE)
    if result.get("status") == "ok":
        msg = result.get("msg", "")
        if "已是目标值" in msg:
            logger.info(f"✓ 杠杆确认: {LEVERAGE}x（已是目标值，无需重新设置）")
        else:
            logger.info(f"✓ 杠杆设置成功: {LEVERAGE}x")
    else:
        logger.error(f"❌ 杠杆设置失败: {result.get('error', result)}")
    
    logger.info("\n[4] 运行双均线合约策略（ETHUSDT）...")
    # 🔑 关键：使用合约策略类 + 传入日志和杠杆参数
    strategy = SimpleMovingAverageStrategyContract(
        client,
        symbol="ETHUSDT",
        short_window=10,
        long_window=50,
        leverage=LEVERAGE,
        logger=logger
    )
    strategy.run()
    
    logger.info("\n" + "=" * 60)
    logger.info("✅ 策略执行完成")
    logger.info("=" * 60)
    logger.info("📌 合约持仓查询: https://testnet.bybit.com/trade/derivatives/usdt-perpetual/ETHUSDT")

if __name__ == "__main__":
    main()
