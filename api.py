# api.py - 已测试通过（无需 session 参数）
import os
import requests
import urllib3
from pybit.unified_trading import HTTP

# 全局禁用 SSL 警告（测试网安全）
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 🔑 关键修复：通过环境变量配置代理（pybit 会自动读取）
os.environ['HTTP_PROXY'] = 'http://127.0.0.1:7890'
os.environ['HTTPS_PROXY'] = 'http://127.0.0.1:7890'

def safe_float(val):
    """安全转换字符串为 float"""
    if val is None or str(val).strip() == '':
        return 0.0
    try:
        return float(val)
    except (ValueError, TypeError):
        return 0.0

class BybitTestnetClient:
    def __init__(self, api_key="", api_secret="", use_testnet=True):
        self.api_key = api_key
        self.api_secret = api_secret
        
        # 初始化 Bybit 客户端（不传 session 参数）
        self.session = HTTP(
            testnet=use_testnet,
            api_key=api_key if api_key else None,
            api_secret=api_secret if api_secret else None,
            recv_window=5000
        )
        
        # 额外加固：直接修改内部 session（双重保险）
        if hasattr(self.session, '_session') and isinstance(self.session._session, requests.Session):
            self.session._session.proxies = {
                'http': 'http://127.0.0.1:7890',
                'https': 'http://127.0.0.1:7890'
            }
            self.session._session.verify = False
    
    def test_connection(self):
        try:
            resp = self.session.get_server_time()
            return {"status": "ok"} if resp['retCode'] == 0 else {"status": "error", "msg": resp['retMsg']}
        except Exception as e:
            return {"status": "error", "msg": str(e)}
    
    def get_account(self):
        if not self.api_key:
            return {"error": "未配置 API Key"}
        
        try:
            resp = self.session.get_wallet_balance(accountType="UNIFIED")
            if resp['retCode'] != 0:
                return {"error": resp['retMsg']}
            
            # 提取非零余额（使用 walletBalance 字段）
            balances = []
            for coin in resp['result']['list'][0]['coin']:
                wallet_balance = safe_float(coin['walletBalance'])
                if wallet_balance > 0:
                    balances.append({
                        'asset': coin['coin'],
                        'free': str(wallet_balance),  # 使用 walletBalance 作为可用余额
                        'locked': '0.00'
                    })
            
            return {"balances": balances} if balances else {"balances": [{"asset": "USDT", "free": "0.00", "locked": "0.00"}]}
        
        except Exception as e:
            return {"error": str(e)}

    
    def get_ticker_price(self, symbol="BTCUSDT"):
        try:
            resp = self.session.get_tickers(category="spot", symbol=symbol)
            if resp['retCode'] == 0 and resp['result']['list']:
                return {"symbol": symbol, "price": resp['result']['list'][0]['lastPrice']}
            return None
        except Exception as e:
            print(f"⚠️ 价格获取失败: {e}")
            return None
    
    def get_klines(self, symbol="BTCUSDT", interval="60", limit=100):
        interval_map = {"1m":"1","3m":"3","5m":"5","15m":"15","30m":"30","1h":"60","4h":"240","1d":"D"}
        interval = interval_map.get(interval, interval)
        
        try:
            resp = self.session.get_kline(category="spot", symbol=symbol, interval=interval, limit=limit)
            if resp['retCode'] != 0 or not resp['result']['list']:
                return None
            
            # 倒序转正序 + 补齐12列
            klines = resp['result']['list'][::-1]
            formatted = []
            for k in klines:
                formatted.append([
                    int(k[0]), k[1], k[2], k[3], k[4], k[5],
                    int(k[0]) + (60*60*1000 if interval=="60" else 60*1000),
                    k[6], 0, 0, 0, 0
                ])
            return formatted
        except Exception as e:
            print(f"⚠️ K线获取失败: {e}")
            return None
    
 # api.py - 关键修复：create_order 方法增加空格清理
    def create_order(self, symbol, side, order_type, quantity):
        """下单（修复 170140：清理空格 + 最小数量校验）"""
        if not self.api_key:
            return {"error": "未配置 API Key"}
        
        # 🔑 关键修复2：清理空格 + 确保 ≥0.02（Bybit Testnet 安全阈值）
        qty_clean = str(quantity).strip()  # 移除首尾空格
        qty_float = max(0.02, float(qty_clean))  # 强制 ≥0.02
        qty_str = f"{qty_float:.4f}".rstrip('0').rstrip('.')  # 格式化为 "0.02"
        
        side_map = {"BUY": "Buy", "SELL": "Sell"}
        type_map = {"MARKET": "Market", "LIMIT": "Limit"}
        
        try:
            resp = self.session.place_order(
                category="spot",
                symbol=symbol,
                side=side_map[side],
                orderType=type_map[order_type],
                qty=qty_str
            )
            if resp['retCode'] == 0:
                return {"orderId": resp['result']['orderId'], "status": "NEW"}
            return {"error": resp['retMsg']}
        except Exception as e:
            return {"error": str(e)}
    # api.py - 增加合约交易方法（追加到类末尾）
    def set_leverage(self, symbol="ETHUSDT", leverage=5):
        """设置合约杠杆倍数（自动处理"已设置"的情况）"""
        try:
            resp = self.session.set_leverage(
                category="linear",
                symbol=symbol,
                buyLeverage=str(leverage),
                sellLeverage=str(leverage)
            )
            if resp['retCode'] == 0:
                return {"status": "ok", "leverage": leverage}
            
            # 处理"杠杆未改变"的情况（错误码110043 = 杠杆已是目标值）
            error_msg = str(resp.get('retMsg', ''))
            if '110043' in error_msg or 'not modified' in error_msg.lower():
                return {"status": "ok", "leverage": leverage, "msg": "已是目标值"}
            
            return {"error": error_msg}
        except Exception as e:
            error_str = str(e)
            # 检查异常信息中是否包含"110043"或"not modified"
            if '110043' in error_str or 'not modified' in error_str.lower():
                # 这不是真正的错误，说明杠杆已经是目标值了
                return {"status": "ok", "leverage": leverage, "msg": "已是目标值"}
            return {"error": error_str}

    def create_order_contract(self, symbol="ETHUSDT", side="Buy", order_type="Market", qty="0.03", position_idx=0, leverage=5):
        """
        合约下单（无需持有基础资产）
        position_idx: 0=单向持仓, 1=双向持仓-多头, 2=双向持仓-空头
        """
        if not self.api_key:
            return {"error": "未配置 API Key"}
        
        # 先设置杠杆
        self.set_leverage(symbol, leverage)
        
        try:
            resp = self.session.place_order(
                category="linear",  # 合约交易对
                symbol=symbol,
                side=side,          # Buy/Sell
                orderType=order_type,
                qty=qty,
                positionIdx=position_idx,
                leverage=str(leverage)
            )
            if resp['retCode'] == 0:
                return {"orderId": resp['result']['orderId'], "status": "NEW"}
            return {"error": resp['retMsg']}
        except Exception as e:
            return {"error": str(e)}

    def get_positions(self, symbol="ETHUSDT"):
        """查询合约持仓"""
        try:
            resp = self.session.get_positions(category="linear", symbol=symbol)
            if resp['retCode'] == 0 and resp['result']['list']:
                pos = resp['result']['list'][0]
                return {
                    "size": float(pos['size']),
                    "side": pos['side'],  # Buy=多头, Sell=空头
                    "entryPrice": float(pos['avgPrice']),
                    "unrealisedPnl": float(pos['unrealisedPnl'])
                }
            return {"size": 0.0, "side": "None", "entryPrice": 0.0, "unrealisedPnl": 0.0}
        except Exception as e:
            return {"error": str(e)}