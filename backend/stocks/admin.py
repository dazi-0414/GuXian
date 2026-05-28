from django.contrib import admin
from .models import Stock, DailyPrice, Favorite, AnalysisRecord


@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'exchange', 'industry', 'market_cap']
    search_fields = ['code', 'name']
    list_filter = ['exchange']


@admin.register(DailyPrice)
class DailyPriceAdmin(admin.ModelAdmin):
    list_display = ['stock', 'date', 'open', 'close', 'change_pct', 'volume']
    list_filter = ['date']
    search_fields = ['stock__code', 'stock__name']


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ['user', 'stock', 'added_at']
    list_filter = ['added_at']


@admin.register(AnalysisRecord)
class AnalysisRecordAdmin(admin.ModelAdmin):
    list_display = ['stock', 'model_used', 'created_at']
    list_filter = ['created_at', 'model_used']
