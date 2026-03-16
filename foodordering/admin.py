from django.contrib import admin
from .models import *
admin.site.register(User)
admin.site.register(Category)
admin.site.register(Food)
admin.site.register(Order)
admin.site.register(OrderAddres)
admin.site.register(PaymentDetail)
admin.site.register(Wishlist)
admin.site.register(Review)
admin.site.register(FoodTracking)