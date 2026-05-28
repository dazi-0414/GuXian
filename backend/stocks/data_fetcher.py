"""
A股数据获取模块 — 基于 AKShare 封装
"""

from __future__ import annotations

import logging
from datetime import date, timedelta
from decimal import Decimal
from typing import Optional

logger = logging.getLogger(__name__)


def fetch_realtime_quote(stock_code: str) -> Optional[dict]:
    """获取单只股票的实时行情"""
    try:
        import akshare as ak
        df = ak.stock_zh_a_spot_em()
        row = df[df['代码'] == stock_code]
        if row.empty:
            return None
        row = row.iloc[0]
        return {
            'code': str(row['代码']),
            'name': str(row['名称']),
            'price': float(row['最新价']),
            'change': float(row['涨跌额']),
            'change_pct': float(row['涨跌幅']),
            'high': float(row['最高']),
            'low': float(row['最低']),
            'open': float(row['开盘']),
            'volume': int(row['成交量']) if '成交量' in row.index else 0,
            'amount': int(row['成交额']) if '成交额' in row.index else 0,
            'turnover_rate': float(row['换手率']) if '换手率' in row.index else 0,
        }
    except Exception as e:
        logger.error(f"获取实时行情失败 {stock_code}: {e}")
        return None


def fetch_kline_data(
    stock_code: str,
    period: str = 'daily',
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> list[dict]:
    """获取K线数据

    Args:
        stock_code: 股票代码（如 '000001'）
        period: 周期 daily/weekly/monthly
        start_date: 起始日期 YYYYMMDD
        end_date: 结束日期 YYYYMMDD
    """
    try:
        import akshare as ak

        if not end_date:
            end_date = date.today().strftime('%Y%m%d')
        if not start_date:
            start_date = (date.today() - timedelta(days=365)).strftime('%Y%m%d')

        df = ak.stock_zh_a_hist(
            symbol=stock_code,
            period=period,
            start_date=start_date,
            end_date=end_date,
            adjust='qfq',  # 前复权
        )

        results = []
        for _, row in df.iterrows():
            results.append({
                'date': str(row['日期']),
                'open': float(row['开盘']),
                'close': float(row['收盘']),
                'high': float(row['最高']),
                'low': float(row['最低']),
                'volume': int(row['成交量']),
                'amount': float(row['成交额']) if '成交额' in row.index else 0,
                'change_pct': float(row['涨跌幅']) if '涨跌幅' in row.index else 0,
            })
        return results
    except Exception as e:
        logger.error(f"获取K线数据失败 {stock_code}: {e}")
        return []


def search_stocks(query: str) -> list[dict]:
    """搜索股票（支持代码或名称模糊查询）"""
    try:
        import akshare as ak
        df = ak.stock_zh_a_spot_em()

        results = []
        for _, row in df.iterrows():
            code = str(row['代码'])
            name = str(row['名称'])
            if query.upper() in code or query in name:
                results.append({
                    'code': code,
                    'name': name,
                    'price': float(row['最新价']),
                    'change_pct': float(row['涨跌幅']),
                })
            if len(results) >= 20:
                break
        return results
    except Exception as e:
        logger.error(f"搜索股票失败 {query}: {e}")
        return []


def get_all_stocks() -> list[dict]:
    """获取全部A股列表"""
    try:
        import akshare as ak
        df = ak.stock_zh_a_spot_em()
        stocks = []
        for _, row in df.iterrows():
            stocks.append({
                'code': str(row['代码']),
                'name': str(row['名称']),
                'price': float(row['最新价']),
                'change_pct': float(row['涨跌幅']),
            })
        return stocks
    except Exception as e:
        logger.error(f"获取全部股票失败: {e}")
        return []


def calculate_ma(prices: list[float], window: int) -> list[Optional[float]]:
    """计算移动平均线"""
    result = []
    for i in range(len(prices)):
        if i < window - 1:
            result.append(None)
        else:
            avg = sum(prices[i - window + 1:i + 1]) / window
            result.append(round(avg, 2))
    return result


def calculate_macd(prices: list[float]) -> dict:
    """计算 MACD 指标"""
    try:
        import numpy as np

        ema12 = [prices[0]]
        ema26 = [prices[0]]

        for i in range(1, len(prices)):
            ema12.append(ema12[-1] * 11/13 + prices[i] * 2/13)
            ema26.append(ema26[-1] * 25/27 + prices[i] * 2/27)

        dif = [round(ema12[i] - ema26[i], 4) for i in range(len(prices))]
        dea = [dif[0]]
        for i in range(1, len(dif)):
            dea.append(round(dea[-1] * 8/10 + dif[i] * 2/10, 4))

        macd = [round(2 * (dif[i] - dea[i]), 4) for i in range(len(prices))]

        return {'dif': dif, 'dea': dea, 'macd': macd}
    except Exception as e:
        logger.error(f"计算MACD失败: {e}")
        return {'dif': [], 'dea': [], 'macd': []}


def calculate_rsi(prices: list[float], window: int = 14) -> list[Optional[float]]:
    """计算 RSI 指标"""
    result = []
    for i in range(len(prices)):
        if i < window:
            result.append(None)
            continue
        gains = 0
        losses = 0
        for j in range(i - window + 1, i + 1):
            change = prices[j] - prices[j - 1]
            if change > 0:
                gains += change
            else:
                losses -= change
        if losses == 0:
            result.append(100)
        else:
            rs = gains / window / (losses / window)
            result.append(round(100 - 100 / (1 + rs), 2))
    return result


def calculate_bollinger(prices: list[float], window: int = 20) -> dict:
    """计算布林带"""
    try:
        import numpy as np
        if len(prices) < window:
            return {'upper': [], 'middle': [], 'lower': []}

        middle = []
        for i in range(len(prices)):
            if i < window - 1:
                middle.append(None)
            else:
                middle.append(round(sum(prices[i-window+1:i+1]) / window, 2))

        upper = []
        lower = []
        for i in range(len(prices)):
            if middle[i] is None:
                upper.append(None)
                lower.append(None)
            else:
                window_prices = prices[max(0,i-window+1):i+1]
                std = np.std(window_prices)
                upper.append(round(middle[i] + 2 * std, 2))
                lower.append(round(middle[i] - 2 * std, 2))

        return {'upper': upper, 'middle': middle, 'lower': lower}
    except Exception as e:
        logger.error(f"计算布林带失败: {e}")
        return {'upper': [], 'middle': [], 'lower': []}
