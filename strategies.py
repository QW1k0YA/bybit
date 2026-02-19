# strategies.py - ETH 优化版 + 定时交易 + 日志
import pandas as pd
import logging
from datetime import datetime

class SimpleMovingAverageStrategyContract:
    """双均线合约策略（支持双向开仓 + 定时交易 + 日志）"""
    def __init__(self, client, symbol="ETHUSDT", short_window=10, long_window=50, 
                 leverage=5, trade_interval=60, logger=None, trade_risk_pct=0.02, trade_min_qty=0.02):
        self.client = client
        self.symbol = symbol
        self.short_window = short_window
        self.long_window = long_window
        self.leverage = leverage  # 杠杆倍数
        self.position = 0  # 0=空仓, 1=多头, -1=空头
        self.trade_interval = trade_interval  # 交易检查间隔（秒）
        # 风险与最小下单量设置
        self.trade_risk_pct = float(trade_risk_pct)  # 每笔使用的账户比例作为保证金（例如0.02 = 2%）
        self.trade_min_qty = float(trade_min_qty)    # 最小下单数量（ETH）
        self.logger = logger or self._create_default_logger()
    
    def _create_default_logger(self):
        """创建日志记录器"""
        logger = logging.getLogger('StrategyLogger')
        logger.setLevel(logging.DEBUG)
        
        # 文件处理器
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = f"logs/strategy_{timestamp}.log"
        
        # 创建 logs 文件夹
        import os
        os.makedirs("logs", exist_ok=True)
        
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
        
        return logger
    
    def fetch_data(self):
        # 合约K线与现货相同接口
        klines = self.client.get_klines(self.symbol, '1h', limit=100)
        if not klines or len(klines) < self.long_window:
            self.logger.warning(f"K线数据不足（需要{self.long_window}条，获得{len(klines) if klines else 0}条）")
            return None
        
        df = pd.DataFrame(klines, columns=[
            'timestamp', 'open', 'high', 'low', 'close', 'volume',
            'close_time', 'quote_volume', 'trades', 'taker_buy_volume',
            'taker_buy_quote_volume', 'ignore'
        ])
        df['close'] = df['close'].astype(float)
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        return df
    
    def calculate_signals(self, df):
        df = df.copy()
        df['SMA_short'] = df['close'].rolling(self.short_window).mean()
        df['SMA_long'] = df['close'].rolling(self.long_window).mean()
        df['signal'] = 0
        df.loc[df['SMA_short'] > df['SMA_long'], 'signal'] = 1   # 做多信号
        df.loc[df['SMA_short'] < df['SMA_long'], 'signal'] = -1  # 做空信号
        return df
    
    def execute_trade(self, signal, current_price):
        # 动态仓位计算：按账户余额 * trade_risk_pct 作为保证金，乘以杠杆得到名义仓位（USD），再除以价格得到数量
        # 示例： balance=1000 USDT, risk_pct=0.02 -> margin=20 USDT, leverage=5 -> notional=100 USDT -> qty = 100 / price
        try:
            account = self.client.get_account()
            usdt_balance = 0.0
            for b in account.get('balances', []):
                if b.get('asset') == 'USDT':
                    usdt_balance = float(b.get('free', 0.0))
                    break
        except Exception:
            usdt_balance = 0.0

        margin_per_trade = max(0.0, usdt_balance * self.trade_risk_pct)
        notional = margin_per_trade * max(1, int(self.leverage))
        qty_float = 0.0
        if current_price and current_price > 0 and notional > 0:
            qty_float = notional / float(current_price)

        # 强制最小数量
        if qty_float < self.trade_min_qty:
            qty_float = self.trade_min_qty

        # 格式化为交易所接受的字符串
        qty = f"{qty_float:.4f}".rstrip('0').rstrip('.')
        
        # 查询当前持仓
        pos = self.client.get_positions(self.symbol)
        current_size = pos.get('size', 0.0)
        current_side = pos.get('side', 'None')
        
        self.logger.info(f"持仓状态 -> {current_side} {current_size:.4f} ETH | 未实现盈亏: ${pos.get('unrealisedPnl', 0):.2f}")
        self.logger.debug(f"动态仓位计算 -> 余额: {usdt_balance:.2f} USDT, risk_pct: {self.trade_risk_pct:.4f}, margin: {margin_per_trade:.4f} USDT, notional: {notional:.4f} USDT, price: {current_price:.2f}, qty: {qty}")
        
        # 信号1：做多
        if signal == 1:
            if current_side == "Sell":  # 有空头 → 平空 + 开多
                self.logger.info(f"平空仓 {current_size:.4f} ETH @ ${current_price:.2f}")
                self.client.create_order_contract(self.symbol, "Buy", "Market", str(current_size), 
                                                 position_idx=0, leverage=self.leverage)
                self.client.create_order_contract(self.symbol, "Buy", "Market", qty, 
                                                 position_idx=0, leverage=self.leverage)
                self.position = 1
                self.logger.info(f"✅ 已开多仓 {qty} ETH | 杠杆: {self.leverage}x")
            elif current_side != "Buy":  # 空仓 → 开多
                order = self.client.create_order_contract(self.symbol, "Buy", "Market", qty, 
                                                         position_idx=0, leverage=self.leverage)
                if "orderId" in str(order):
                    self.position = 1
                    self.logger.info(f"✅ 已开多仓 {qty} ETH | 订单ID: {order['orderId']} | 杠杆: {self.leverage}x")
                else:
                    self.logger.error(f"开多失败: {order}")
        
        # 信号-1：做空
        elif signal == -1:
            if current_side == "Buy":  # 有多头 → 平多 + 开空
                self.logger.info(f"平多仓 {current_size:.4f} ETH @ ${current_price:.2f}")
                self.client.create_order_contract(self.symbol, "Sell", "Market", str(current_size), 
                                                 position_idx=0, leverage=self.leverage)
                self.client.create_order_contract(self.symbol, "Sell", "Market", qty, 
                                                 position_idx=0, leverage=self.leverage)
                self.position = -1
                self.logger.info(f"✅ 已开空仓 {qty} ETH | 杠杆: {self.leverage}x")
            elif current_side != "Sell":  # 空仓 → 开空
                order = self.client.create_order_contract(self.symbol, "Sell", "Market", qty, 
                                                         position_idx=0, leverage=self.leverage)
                if "orderId" in str(order):
                    self.position = -1
                    self.logger.info(f"✅ 已开空仓 {qty} ETH | 订单ID: {order['orderId']} | 杠杆: {self.leverage}x")
                else:
                    self.logger.error(f"开空失败: {order}")
    
    def run(self):
        df = self.fetch_data()
        if df is None:
            return
        
        df = self.calculate_signals(df)
        if df.empty or df['signal'].iloc[-1] == 0:
            self.logger.debug("暂无交易信号")
            return
        
        latest_signal = df['signal'].iloc[-1]
        current_price = df['close'].iloc[-1]
        
        signal_text = '做多' if latest_signal > 0 else '做空'
        self.logger.info(f"📊 合约策略信号: {signal_text} | 价格: ${current_price:.2f}")
        self.logger.debug(f"短均线({self.short_window}): {df['SMA_short'].iloc[-1]:.2f}, 长均线({self.long_window}): {df['SMA_long'].iloc[-1]:.2f}")
        
        self.execute_trade(latest_signal, current_price)