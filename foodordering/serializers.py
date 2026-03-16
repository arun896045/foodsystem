#Django model ko json me convert  is called (serialization)
# Json ko Django model me convert is called (deserialization)
from .models import *
from rest_framework import serializers
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model=Category
        fields=['id','category_name','creation_date']


class FoddSerializer(serializers.ModelSerializer):
    category_name=serializers.CharField(source='category.category_name',read_only=True)
    image=serializers.ImageField(required=False)
    is_available=serializers.BooleanField(required=False,default=True)
    class Meta:
        model=Food
        fields=["id","category_name","category","item_name","item_proce",'item_description','image', 'item_quantity','is_available']

class CartOrderSerializer(serializers.ModelSerializer):
    food=FoddSerializer()
    class Meta:
        model=Order
        fields=['id','food','quantity']

class MyOrdersListeSerializer(serializers.ModelSerializer):
    order_final_status=serializers.SerializerMethodField()
    class Meta:
        model=OrderAddres
        fields=['order_number','order_time','order_final_status']
    def get_order_final_status(self,obj):
        return obj.order_final_status or "Waiting for Restaurant confirmation"    
    
class OrderSerializer(serializers.ModelSerializer):
    food=FoddSerializer()
    class Meta:
        model=Order
        fields=['food','quantity',] 


class OrderAddresSerializer(serializers.ModelSerializer):
    payment_mode=serializers.SerializerMethodField()
    class Meta:
        model=OrderAddres
        fields=['order_number','address','order_time','order_final_status','payment_mode']   
    def get_payment_mode(self,obj):
            try:
               payment= PaymentDetail.objects.get(order_number=obj.order_number)
               return payment.payment_mode
            except PaymentDetail.DoesNotExist:
                return None  
class Userserialiser(serializers.ModelSerializer):
   class Meta:
       model=User
       fields=["id",'first_name','last_name','email','mobile','reg_date']
   
class  OrderSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model=OrderAddres
        fields=['id','order_number','order_time']  

class OrderDetailSerializer(serializers.ModelSerializer):
    user_first_name=serializers.CharField(source="user.first_name")
    user_last_name=serializers.CharField(source="user.last_name")
    user_email=serializers.CharField(source="user.email")
    user_mobile=serializers.CharField(source="user.mobile")
    class Meta:
        model=OrderAddres
        fields=['order_number','order_time','order_final_status',"address"
                ,"user_first_name","user_last_name","user_email","user_mobile"]  

class OrderedFoodSerializer(serializers.ModelSerializer):
    item_name=serializers.CharField(source="food.item_name",read_only=True)
    item_proce=serializers.DecimalField(source="food.item_proce", max_digits=10,
        decimal_places=2,
        read_only=True)
    image=serializers.ImageField(source="food.image",read_only=True) 
    class Meta:
     model=Order
     fields=['item_name','item_proce','image']

class FoodTrackingSerializer(serializers.ModelSerializer):
    class Meta:
        model=FoodTracking
        fields=['remark','status','status_date','order_cancelled_by_user']
## wishlist serializer
class WishlistSerializer(serializers.ModelSerializer):
       item_name= serializers.CharField(source='food.item_name')
       item_proce= serializers.CharField(source='food.item_proce')
       description= serializers.CharField(source='food.item_description')
       image= serializers.ImageField(source='food.image')
       available=serializers.BooleanField(source='food.is_available')
       class Meta:
        model=Wishlist
        fields=["food_id","item_name","item_proce","description","image","available"]


class ReviewSerializer(serializers.ModelSerializer):
    user_name=serializers.SerializerMethodField()
    food_name=serializers.CharField(source='food.item_name',read_only=True)
    user_id=serializers.IntegerField(source="user.id",read_only=True)
    class Meta:
        model=Review
        fields=['id','user','user_id','user_name','food','food_name','rating','comment','created_at']
  


    def get_user_name(self,obj):
        return f"{obj.user.first_name} {obj.user.last_name}"  