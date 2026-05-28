from rest_framework import serializers
from .models import Stock, DailyPrice, Favorite, AnalysisRecord


class StockSerializer(serializers.ModelSerializer):
    class Meta:
        model = Stock
        fields = ['id', 'code', 'name', 'exchange', 'industry', 'market_cap']


class StockListSerializer(serializers.Serializer):
    """用于返回实时行情列表"""
    code = serializers.CharField()
    name = serializers.CharField()
    price = serializers.FloatField()
    change_pct = serializers.FloatField()


class DailyPriceSerializer(serializers.ModelSerializer):
    class Meta:
        model = DailyPrice
        fields = ['date', 'open', 'high', 'low', 'close', 'volume', 'amount', 'change_pct']


class KlineQuerySerializer(serializers.Serializer):
    code = serializers.CharField(required=True)
    period = serializers.ChoiceField(choices=['daily', 'weekly', 'monthly'], default='daily')
    start_date = serializers.CharField(required=False, allow_blank=True)
    end_date = serializers.CharField(required=False, allow_blank=True)


class FavoriteSerializer(serializers.ModelSerializer):
    stock_name = serializers.CharField(source='stock.name', read_only=True)
    stock_code = serializers.CharField(source='stock.code', read_only=True)

    class Meta:
        model = Favorite
        fields = ['id', 'stock', 'stock_code', 'stock_name', 'note', 'added_at']
        extra_kwargs = {'stock': {'write_only': True}}


class AnalysisRecordSerializer(serializers.ModelSerializer):
    stock_name = serializers.CharField(source='stock.name', read_only=True)
    stock_code = serializers.CharField(source='stock.code', read_only=True)

    class Meta:
        model = AnalysisRecord
        fields = ['id', 'stock', 'stock_code', 'stock_name', 'prompt', 'result', 'model_used', 'created_at']
        read_only_fields = ['result', 'model_used', 'created_at']


class AIAnalysisRequestSerializer(serializers.Serializer):
    code = serializers.CharField(required=True)
    prompt = serializers.CharField(required=False, default='')
