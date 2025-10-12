# models.py
from auditlog.registry import auditlog
from django.db import models
from simple_history.models import SimpleHistoryModel

class Product(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)

auditlog.register(Product)

# Базовый класс для всех моделей
class AuditedModel(SimpleHistoryModel):
    class Meta:
        abstract = True  # Не создаёт отдельную таблицу

# Пример моделей
class Product(AuditedModel):
    name = models.CharField(max_length=100)

class Order(AuditedModel):
    total = models.DecimalField(max_digits=10, decimal_places=2)