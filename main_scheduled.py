# main_scheduled.py - 定时交易策略主入口
import logging
import time
import schedule
from datetime import datetime
from api import BybitTestnetClient
from strategies import SimpleMovingAverageStrategyContract

API_KEY = "WariAYhxOEtKUiVYrK"
API_SECRET = "tgTUGfiaEXfVjd86xeYer4jBHFe8eWA5kjuH"

# 全局日志记录器
logger = logging.getLogger('ScheduledTrading')

def setup_logger():
    """设置日志系统"""
    logger.setLevel(logging.DEBUG)
    
    # 创建 logs 文件夹
    import os
    os.makedirs("logs", exist_ok=True)
    
    # 文件处理器
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = f"logs/trading_{timestamp}.log"
    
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
    
    return log_file

def execute_trade_task(client, strategy):
    """交易执行任务"""
    logger.info("=" * 60)
    logger.info("开始执行定时交易检查")
    logger.info(f"当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 60)
    
    try:
        strategy.run()
        logger.info("✅ 交易检查完成\n")
    except Exception as e:
        logger.error(f"❌ 交易执行出错: {e}", exc_info=True)
        logger.error("="*60 + "\n")

def schedule_trading(trade_interval=60, leverage=5, run_duration=None):
    """
    定时交易主函数
    
    参数:
    - trade_interval: 交易检查间隔（秒），默认60秒
    - leverage: 杠杆倍数（1-50），建议3-10，默认5
    - run_duration: 运行时长（秒），None则无限运行
    """
    log_file = setup_logger()
    logger.info("=" * 60)
    logger.info("🚀 Bybit 定时量化交易系统启动")
    logger.info("=" * 60)
    logger.info(f"交易间隔: {trade_interval}秒")
    logger.info(f"杠杆倍数: {leverage}x")
    if run_duration:
        logger.info(f"运行时长: {run_duration}秒 (~{run_duration/60:.1f}分钟)")
    else:
        logger.info("运行时长: 无限期运行（按 Ctrl+C 停止）")
    logger.info(f"日志文件: {log_file}")
    logger.info("=" * 60 + "\n")
    
    # 初始化客户端
    client = BybitTestnetClient(API_KEY, API_SECRET, use_testnet=True)
    
    # 连接测试
    logger.info("[1] 连接测试...")
    if client.test_connection().get("status") == "ok":
        logger.info("✓ Bybit Testnet 连接成功")
    else:
        logger.error("❌ 连接失败，请检查网络或API密钥")
        return
    
    # 查询账户信息
    logger.info("[2] 查询账户信息...")
    account = client.get_account()
    for b in account.get("balances", []):
        if b["asset"] == "USDT":
            usdt_balance = float(b['free'])
            logger.info(f"💰 USDT 余额: {usdt_balance:.2f}")
            
            # 计算最大可用保证金
            est_margin = usdt_balance / leverage
            logger.info(f"💡 以{leverage}x杠杆，最多可开约 {est_margin:.2f} USDT 保证金的仓位")
            break
    
    # 设置杠杆
    logger.info(f"\n[3] 设置杠杆倍数: {leverage}x")
    result = client.set_leverage("ETHUSDT", leverage)
    if result.get("status") == "ok":
        msg = result.get("msg", "")
        if "已是目标值" in msg:
            logger.info(f"✓ 杠杆确认: {leverage}x（已是目标值，无需重新设置）")
        else:
            logger.info(f"✓ 杠杆设置成功: {leverage}x")
    else:
        logger.error(f"❌ 杠杆设置失败: {result.get('error', result)}")
    
    # 创建策略实例
    logger.info("\n[4] 初始化双均线合约策略...")
    strategy = SimpleMovingAverageStrategyContract(
        client,
        symbol="ETHUSDT",
        short_window=10,
        long_window=50,
        leverage=leverage,
        trade_interval=trade_interval,
        logger=logger
    )
    logger.info("✓ 策略已初始化\n")
    
    # 定时任务调度
    logger.info("[5] 启动定时交易...")
    schedule.every(trade_interval).seconds.do(execute_trade_task, client=client, strategy=strategy)
    
    start_time = time.time()
    
    try:
        while True:
            # 检查运行时长
            if run_duration and (time.time() - start_time) > run_duration:
                logger.info("\n" + "=" * 60)
                logger.info("⏱️  运行时长已到，系统停止")
                logger.info("=" * 60)
                break
            
            # 执行定时任务
            schedule.run_pending()
            time.sleep(1)
    
    except KeyboardInterrupt:
        logger.info("\n" + "=" * 60)
        logger.info("🛑 用户停止信号，系统关闭")
        logger.info("=" * 60)
    
    except Exception as e:
        logger.error(f"\n❌ 系统出错: {e}", exc_info=True)
        logger.error("=" * 60)
    
    finally:
        logger.info("\n✅ 定时交易系统已安全关闭")
        elapsed = time.time() - start_time
        logger.info(f"运行时长: {elapsed/60:.1f} 分钟")

if __name__ == "__main__":
    print("=" * 60)
    print("Bybit 定时量化交易系统 - 参数配置")
    print("=" * 60)
    
    # 配置参数
    TRADE_INTERVAL = 60  # 交易检查间隔（秒）
    LEVERAGE = 5         # 杠杆倍数（推荐 3-10）
    RUN_DURATION = None  # 运行时长（秒），None=无限运行
    
    print(f"交易间隔: {TRADE_INTERVAL}秒")
    print(f"杠杆倍数: {LEVERAGE}x")
    print(f"运行时长: {'无限期' if RUN_DURATION is None else f'{RUN_DURATION}秒'}")
    print("=" * 60)
    print("按 Ctrl+C 停止程序\n")
    
    # 启动定时交易
    schedule_trading(
        trade_interval=TRADE_INTERVAL,
        leverage=LEVERAGE,
        run_duration=RUN_DURATION
    )
