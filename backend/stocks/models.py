from django.db import models
from django.contrib.auth.models import User


class Stock(models.Model):
    """股票基本信息"""
    EXCHANGE_CHOICES = [
        ('SSE', '上交所'),
        ('SZSE', '深交所'),
        ('BJSE', '北交所'),
    ]

    code = models.CharField('股票代码', max_length=10, unique=True, db_index=True)
    name = models.CharField('股票名称', max_length=50)
    exchange = models.CharField('交易所', max_length=10, choices=EXCHANGE_CHOICES, blank=True)
    industry = models.CharField('行业', max_length=50, blank=True)
    market_cap = models.BigIntegerField('总市值', null=True, blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        verbose_name = '股票'
        verbose_name_plural = '股票'
        ordering = ['code']

    def __str__(self):
        return f'{self.code} {self.name}'


class DailyPrice(models.Model):
    """日线价格数据"""
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='prices', verbose_name='股票')
    date = models.DateField('日期', db_index=True)
    open = models.DecimalField('开盘价', max_digits=12, decimal_places=2)
    high = models.DecimalField('最高价', max_digits=12, decimal_places=2)
    low = models.DecimalField('最低价', max_digits=12, decimal_places=2)
    close = models.DecimalField('收盘价', max_digits=12, decimal_places=2)
    volume = models.BigIntegerField('成交量')
    amount = models.BigIntegerField('成交额', null=True, blank=True)
    change_pct = models.DecimalField('涨跌幅%', max_digits=6, decimal_places=2, null=True, blank=True)

    class Meta:
        verbose_name = '日线数据'
        verbose_name_plural = '日线数据'
        unique_together = ['stock', 'date']
        ordering = ['-date']

    def __str__(self):
        return f'{self.stock.code} {self.date} 收盘:{self.close}'


class Favorite(models.Model):
    """用户自选股"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites', verbose_name='用户')
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='favorited_by', verbose_name='股票')
    note = models.CharField('备注', max_length=200, blank=True)
    added_at = models.DateTimeField('添加时间', auto_now_add=True)

    class Meta:
        verbose_name = '自选股'
        verbose_name_plural = '自选股'
        unique_together = ['user', 'stock']
        ordering = ['-added_at']

    def __str__(self):
        return f'{self.user.username} - {self.stock.code}'


class AnalysisRecord(models.Model):
    """AI 分析记录"""
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='用户')
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='analyses', verbose_name='股票')
    prompt = models.TextField('分析诉求', blank=True)
    result = models.TextField('分析结果')
    model_used = models.CharField('使用模型', max_length=50, default='gpt-4o-mini')
    created_at = models.DateTimeField('分析时间', auto_now_add=True)

    class Meta:
        verbose_name = 'AI分析记录'
        verbose_name_plural = 'AI分析记录'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.stock.code} AI分析 {self.created_at:%Y-%m-%d %H:%M}'
