"""AI 分析服务 — 调用大语言模型分析股票数据"""

from __future__ import annotations

import json
import logging
from typing import Optional

from django.conf import settings

logger = logging.getLogger(__name__)

ANALYSIS_PROMPT = """你是一位资深的股票分析师。请根据以下数据对{stock_name}({stock_code})进行技术面分析。

## 近期行情数据（最近20个交易日）
{kline_data}

## 技术指标
- MA5: {ma5}
- MA10: {ma10}
- MA20: {ma20}
- MACD: DIF={dif}, DEA={dea}, MACD柱={macd}
- RSI(14): {rsi}
- 布林带上轨: {boll_upper}, 中轨: {boll_middle}, 下轨: {boll_lower}

请从以下几个维度进行分析：
1. **趋势判断** — 当前处于上升/下降/震荡趋势？
2. **技术指标解读** — MACD/RSI/布林带等指标说明了什么？
3. **支撑与压力位** — 关键的支撑位和压力位在哪？
4. **风险提示** — 当前需要注意哪些风险？
5. **综合建议** — 短期和中期怎么看？

请用专业但易懂的语言，保持客观，明确说明这只是技术分析参考，不构成投资建议。
"""


def analyze_stock(
    stock_name: str,
    stock_code: str,
    kline_data: list[dict],
    indicators: dict,
    api_key: Optional[str] = None,
    model: Optional[str] = None,
) -> str:
    """调用 LLM 分析股票

    Returns:
        分析结果文本
    """
    api_key = api_key or settings.OPENAI_API_KEY
    model = model or getattr(settings, 'AI_MODEL', 'gpt-4o-mini')

    if not api_key:
        return _fallback_analysis(kline_data, indicators)

    # 格式化K线数据
    kline_text = _format_kline(kline_data)
    ma = indicators.get('ma', {})
    macd = indicators.get('macd', {})
    rsi = indicators.get('rsi', [])
    boll = indicators.get('bollinger', {})

    prompt = ANALYSIS_PROMPT.format(
        stock_name=stock_name,
        stock_code=stock_code,
        kline_data=kline_text,
        ma5=ma.get('ma5', 'N/A'),
        ma10=ma.get('ma10', 'N/A'),
        ma20=ma.get('ma20', 'N/A'),
        dif=macd.get('dif', 'N/A'),
        dea=macd.get('dea', 'N/A'),
        macd=macd.get('macd', 'N/A'),
        rsi=rsi[-1] if rsi else 'N/A',
        boll_upper=boll.get('upper', 'N/A'),
        boll_middle=boll.get('middle', 'N/A'),
        boll_lower=boll.get('lower', 'N/A'),
    )

    try:
        import openai
        client = openai.OpenAI(api_key=api_key, base_url=settings.OPENAI_BASE_URL or None)

        response = client.chat.completions.create(
            model=model,
            messages=[
                {'role': 'system', 'content': '你是一位专业的股票技术分析师。回答简洁专业，用中文。'},
                {'role': 'user', 'content': prompt},
            ],
            temperature=0.5,
            max_tokens=1500,
        )
        return response.choices[0].message.content or ''
    except Exception as e:
        logger.error(f"AI分析调用失败: {e}")
        return _fallback_analysis(kline_data, indicators)


def _fallback_analysis(kline_data: list[dict], indicators: dict) -> str:
    """AI不可用时，基于规则生成简单的分析"""
    if not kline_data or len(kline_data) < 2:
        return '数据不足，无法进行分析。'

    closes = [d['close'] for d in kline_data]
    latest = kline_data[-1]
    change_pct = latest.get('change_pct', 0)

    lines = [f'📊 {latest.get("date", "最新")} 收盘价: {latest["close"]} 涨跌幅: {change_pct:+.2f}%']

    # 简单趋势判断
    if len(closes) >= 5:
        ma5 = sum(closes[-5:]) / 5
        if closes[-1] > ma5:
            lines.append('📈 短期价格处于5日均线之上，偏强')
        else:
            lines.append('📉 短期价格处于5日均线之下，偏弱')

    # RSI
    rsi = indicators.get('rsi', [])
    if rsi and rsi[-1]:
        if rsi[-1] > 70:
            lines.append('⚠️ RSI偏高，可能存在超买风险')
        elif rsi[-1] < 30:
            lines.append('💡 RSI偏低，可能存在超卖机会')
        else:
            lines.append(f'✅ RSI处于正常区间 ({rsi[-1]:.1f})')

    # MACD
    macd = indicators.get('macd', {})
    dif_values = macd.get('dif', [])
    dea_values = macd.get('dea', [])
    if dif_values and dea_values and len(dif_values) >= 2:
        if dif_values[-1] > dea_values[-1] and dif_values[-2] <= dea_values[-2]:
            lines.append('🔀 MACD出现金叉信号')
        elif dif_values[-1] < dea_values[-1] and dif_values[-2] >= dea_values[-2]:
            lines.append('🔀 MACD出现死叉信号')

    lines.append('\n*此分析基于简单规则生成，不构成投资建议*')
    return '\n'.join(lines)


def _format_kline(kline_data: list[dict]) -> str:
    """格式化K线数据为文本"""
    lines = []
    for d in kline_data[-20:]:
        lines.append(
            f"{d['date']} | 开:{d['open']} 高:{d['high']} 低:{d['low']} "
            f"收:{d['close']} 量:{d['volume']} 涨跌:{d.get('change_pct', 0):+.2f}%"
        )
    return '\n'.join(lines)
