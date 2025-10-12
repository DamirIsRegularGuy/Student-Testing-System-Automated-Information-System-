from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin
from .models import Product, Order

admin.site.register(Product, SimpleHistoryAdmin)
admin.site.register(Order, SimpleHistoryAdmin)