"""核心 API 视图"""
from __future__ import annotations

import logging
from datetime import date, timedelta

from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from rest_framework import status, viewsets
from rest_framework.decorators import api_view, action
from rest_framework.response import Response

from .ai_service import analyze_stock
from .data_fetcher import (
    fetch_kline_data,
    fetch_realtime_quote,
    search_stocks,
    get_all_stocks,
    calculate_ma,
    calculate_macd,
    calculate_rsi,
    calculate_bollinger,
)
from .models import Stock, DailyPrice, Favorite, AnalysisRecord
from .serializers import (
    StockSerializer,
    DailyPriceSerializer,
    FavoriteSerializer,
    AnalysisRecordSerializer,
    AIAnalysisRequestSerializer,
)

logger = logging.getLogger(__name__)


# ── 行情数据 ──────────────────────────────────────────────────────

@api_view(['GET'])
def stock_quote(request):
    """获取股票实时行情"""
    code = request.GET.get('code', '').strip()
    if not code:
        return Response({'error': '请提供股票代码'}, status=400)
    data = fetch_realtime_quote(code)
    if data is None:
        return Response({'error': '未找到该股票'}, status=404)
    return Response(data)


@api_view(['GET'])
def stock_kline(request):
    """获取K线数据（含技术指标）"""
    code = request.GET.get('code', '').strip()
    period = request.GET.get('period', 'daily')
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')

    if not code:
        return Response({'error': '请提供股票代码'}, status=400)

    kline = fetch_kline_data(code, period, start_date, end_date)
    if not kline:
        return Response({'error': '获取K线数据失败'}, status=404)

    closes = [d['close'] for d in kline]

    # 计算技术指标
    indicators = {
        'ma5': calculate_ma(closes, 5),
        'ma10': calculate_ma(closes, 10),
        'ma20': calculate_ma(closes, 20),
        'ma60': calculate_ma(closes, 60),
        'macd': calculate_macd(closes),
        'rsi': calculate_rsi(closes),
        'bollinger': calculate_bollinger(closes),
    }

    # 将指标合并到K线数据中
    result = []
    for i, d in enumerate(kline):
        entry = {
            **d,
            'ma5': indicators['ma5'][i],
            'ma10': indicators['ma10'][i],
            'ma20': indicators['ma20'][i],
            'ma60': indicators['ma60'][i],
            'rsi': indicators['rsi'][i],
        }
        if indicators['macd']['dif']:
            entry['macd_dif'] = indicators['macd']['dif'][i]
            entry['macd_dea'] = indicators['macd']['dea'][i]
            entry['macd'] = indicators['macd']['macd'][i]
        if indicators['bollinger']['upper']:
            entry['boll_upper'] = indicators['bollinger']['upper'][i]
            entry['boll_middle'] = indicators['bollinger']['middle'][i]
            entry['boll_lower'] = indicators['bollinger']['lower'][i]
        result.append(entry)

    return Response({
        'code': code,
        'period': period,
        'data': result,
    })


@api_view(['GET'])
def stock_search(request):
    """搜索股票"""
    query = request.GET.get('q', '').strip()
    if not query or len(query) < 1:
        return Response({'error': '请输入搜索关键词'}, status=400)
    results = search_stocks(query)
    return Response(results)


@api_view(['GET'])
def stock_list(request):
    """获取全部股票列表"""
    results = get_all_stocks()
    return Response(results)


# ── AI 分析 ──────────────────────────────────────────────────────

@api_view(['POST'])
def ai_analyze(request):
    """AI 分析股票"""
    serializer = AIAnalysisRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=400)

    code = serializer.validated_data['code']
    prompt = serializer.validated_data.get('prompt', '')

    # 获取K线数据和指标
    kline = fetch_kline_data(code)
    if not kline:
        return Response({'error': '获取股票数据失败'}, status=404)

    closes = [d['close'] for d in kline]
    indicators = {
        'ma': {'ma5': calculate_ma(closes, 5), 'ma10': calculate_ma(closes, 10), 'ma20': calculate_ma(closes, 20)},
        'macd': calculate_macd(closes),
        'rsi': calculate_rsi(closes),
        'bollinger': calculate_bollinger(closes),
    }

    # 获取股票名称
    quote = fetch_realtime_quote(code)
    stock_name = quote['name'] if quote else code

    # 调用AI分析
    result = analyze_stock(stock_name, code, kline, indicators)

    # 保存分析记录
    try:
        stock_obj, _ = Stock.objects.get_or_create(
            code=code,
            defaults={'name': stock_name}
        )
        AnalysisRecord.objects.create(
            user=request.user if request.user.is_authenticated else None,
            stock=stock_obj,
            prompt=prompt,
            result=result,
        )
    except Exception as e:
        logger.warning(f"保存分析记录失败: {e}")

    return Response({
        'code': code,
        'name': stock_name,
        'result': result,
        'indicators': {
            'last_close': closes[-1] if closes else 0,
            'rsi': indicators['rsi'][-1] if indicators['rsi'] else None,
        }
    })


# ── 自选股 ──────────────────────────────────────────────────────

class FavoriteViewSet(viewsets.ModelViewSet):
    """自选股管理"""
    serializer_class = FavoriteSerializer

    def get_queryset(self):
        if self.request.user.is_authenticated:
            return Favorite.objects.filter(user=self.request.user)
        # 未登录用户基于 session
        return Favorite.objects.none()

    def perform_create(self, serializer):
        if self.request.user.is_authenticated:
            serializer.save(user=self.request.user)
        else:
            serializer.save()

    @action(detail=False, methods=['DELETE'])
    def remove(self, request):
        stock_id = request.data.get('stock_id') or request.query_params.get('stock_id')
        if not stock_id:
            return Response({'error': '请提供股票ID'}, status=400)
        self.get_queryset().filter(stock_id=stock_id).delete()
        return Response({'status': 'ok'})


# ── 分析历史 ──────────────────────────────────────────────────────

class AnalysisHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    """AI分析历史"""
    serializer_class = AnalysisRecordSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return AnalysisRecord.objects.filter(user=user)
        return AnalysisRecord.objects.none()
