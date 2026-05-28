from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'favorites', views.FavoriteViewSet, basename='favorite')
router.register(r'analysis-history', views.AnalysisHistoryViewSet, basename='analysis-history')

urlpatterns = [
    # 行情
    path('quote/', views.stock_quote, name='stock-quote'),
    path('kline/', views.stock_kline, name='stock-kline'),
    path('search/', views.stock_search, name='stock-search'),
    path('stocks/', views.stock_list, name='stock-list'),
    # AI
    path('analyze/', views.ai_analyze, name='ai-analyze'),
    # 用户
    path('', include(router.urls)),
]
