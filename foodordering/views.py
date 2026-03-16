from django.shortcuts import render
from rest_framework.decorators import api_view,parser_classes
from django.contrib.auth import authenticate
from rest_framework.response import Response
from .models import *
# Create your views here.
#genrate random number
def index(request):
    print("hello I am index function")
    return render(request,'index.html')
def make_unique_order_number():
    while True:
        num=str(random.randint(100000000,999999999))
        if not OrderAddres.objects.filter(order_number=num).exists():
            return num


@api_view(['POST'])
def admin_login_api(request):
    username=request.data.get('username')
    password=request.data.get('password')
    user= authenticate(username=username,password=password)
    if user is not None and user.is_staff:
        return Response({"message":"Login successful","username":username},status=200)
    return Response({"message":"Inavlid Credentials "},status=401)


# This is the Insert IPI to add Food CAtegory
@api_view(['POST'])
def add_category_api(request):
   category=request.data.get('category_name')
   Category.objects.create(category_name=category)
   return Response({'message':'Category has been created'},status=201)


# this is the api of Fetch category From food Category
# then it is required to change in json form data so we have to use
#serializations module of django
from .serializers import *

@api_view(['GET'])
def list_categories(request):
   categories= Category.objects.all()
   serializer= CategorySerializer(categories,many=True)
   return Response(serializer.data)



from rest_framework.parsers import MultiPartParser,FormParser
@api_view(['POST'])
@parser_classes([MultiPartParser,FormParser])
def add_food_item(request): 
    serializer= FoddSerializer(data=request.data)
    
    if serializer.is_valid():
        serializer.save()
        return Response({"message":"Food Item has been added"},status=201)
    print({"Error":serializer.errors})
    return Response({"message":"Something went wrong"},status=400)

#manage food view start herer
@api_view(['GET'])
def get_food_Item(request):
    all_food=Food.objects.all()
    serializer=FoddSerializer(all_food,many=True)
   
    return Response(serializer.data)

@api_view(['GET'])
def food_search(request):
   query=request.GET.get('q',"")
   foods=Food.objects.filter(item_name__icontains=query)
   serializer=FoddSerializer(foods,many=True)
   return Response(serializer.data)

import random
@api_view(['GET'])
def random_foods(request):
    foods=list(Food.objects.all())
    random.shuffle(foods) # shuffle position ke according item ko suffel karta 
    limited_foods=foods[0:9]
    
    serializer=FoddSerializer(limited_foods,many=True)
    return Response(serializer.data)
# this api is user register
from django.contrib.auth.hashers import make_password
@api_view(['POST'])
def register(request):
    fname=request.data.get('firstName')
    lname=request.data.get('lastName')
    mobile=request.data.get('mobile')
    email=request.data.get('Email')
    password=request.data.get('password')
    if User.objects.filter(email=email).exists() or User.objects.filter(mobile=mobile).exists():
        return Response({"message":"Email or mobile already registered"},status=400)
    User.objects.create(first_name=fname,last_name=lname,email=email,mobile=mobile,
                        password=make_password(password))
    return Response({"message":"User registered successfylly"},status=201)
   

from django.db.models import Q 
from django.contrib.auth.hashers import check_password
@api_view(['POST'])
def loging(request):
    username=request.data.get('emailcont')
    password=request.data.get('password')
    
    try:
        user =User.objects.get(Q(email=username)|Q(mobile=username))
         
        if check_password(password,user.password):   
            return Response({"message":"Login successfull","userId":user.id,"userName":f"{user.first_name} {user.last_name}"},status=201)
    except:
         print("this is the except block")
         return Response({"message":"Invalid Credentials"},status=401)
from django.shortcuts import get_object_or_404
@api_view(['GET'])
def food_details(request,id):
    #foods =Food.objects.get(id=id)
    foods =get_object_or_404(Food,id=id)
    serializer=FoddSerializer(foods)
    return Response(serializer.data)

@api_view(['POST'])
def cart_add(request):
    userId=request.data.get('userId')
    foodId=request.data.get("foodId")    
    try:
        user=get_object_or_404(User,id=userId)
        food=get_object_or_404(Food,id=foodId)
        order,created=Order.objects.get_or_create(
            user=user,
            food=food,
            is_order_placed=False,
            defaults={'quantity':1}
           )
        if not created:
            order.quantity+=1
            order.save()
        return Response({'message':"Food added to cart successfully"},status=200)   
    except Exception as e:
        print("Error:",e)
        return Response({'message':"Enternal server error"},status=401)
        

#cart_item code start here
@api_view(['GET'])
def cart_item(request,id):
    orders=Order.objects.filter(user_id=id,is_order_placed=False).select_related('food')
    serializer=CartOrderSerializer(orders,many=True)
    return Response(serializer.data)
# update function start herer
@api_view(['PUT'])
def  cart_udate_quantity(request):
   order_id= request.data.get('orderId')
   quantity= request.data.get('quantity')
   try:
      order= Order.objects.get(id=order_id,is_order_placed=False)
      order.quantity=quantity
      order.save()
      return Response({"message":"quantity successfylly"},status=200)

   except:
       return Response({"message":"Data not found!"},status=404) 
   
# deleted code start here
@api_view(['DElETE'])
def card_delete(request,id):
    try:
      order=Order.objects.get(id=id,is_order_placed=False)
      order.delete()
      return Response({"message":"Item delete from Card"},status=200)
    except:
        
     return Response({"message":"Data not found"},status=404)

#place order Api
@api_view(['POST'])
def Place_order(request):
    userId=request.data.get('userId')
    address=request.data.get("address") 
    paymentMode=request.data.get('paymentMode') 
    cardnumber=request.data.get('cardNumber') 
    expiry=request.data.get('expiry')
    cvv=request.data.get('cvv')
    try:
           order=Order.objects.filter(user_id=userId,is_order_placed=False)
           order_number=make_unique_order_number()
           order.update(order_number=order_number,is_order_placed=True)
           OrderAddres.objects.create(user_id=userId,
                                      order_number=order_number,
                                      address=address,
                                      )
           PaymentDetail.objects.create(
               user_id=userId,
               order_number=order_number,
               payment_mode=paymentMode,
               card_number=cardnumber if paymentMode=='online' else None,
               expiry_date=expiry if paymentMode=="online" else None,
               cvv=cvv if paymentMode=="online" else None,

           )
           return Response({'message':f'Order Placed successfully! Order No:{order_number}'},status=201)
    except Exception as e:
        print("error",e)
        return Response({'message':"Enternal server error"},status=401)
       
# order view start herer
@api_view(['GET'])
def orders(request,id):
    orders=OrderAddres.objects.filter(user_id=id).order_by('-id')
    serializer=MyOrdersListeSerializer(orders,many=True)
    return Response(serializer.data)
@api_view(['GET'])
def by_order_number(request,id):
    orders=Order.objects.filter(order_number=id,is_order_placed=True).order_by('-id').select_related('food')
    serializer=OrderSerializer(orders,many=True)
    return Response(serializer.data)
    

@api_view(['GET'])
def order_address(request,id):
    orderAddres=OrderAddres.objects.get(order_number=id)
    serializer=OrderAddresSerializer(orderAddres)
    return Response(serializer.data)

from django.shortcuts import render
def invoice(request,id):
    orders=Order.objects.filter(order_number=id,is_order_placed=True).order_by('-id').select_related('food')
    orderAddres=OrderAddres.objects.get(order_number=id)
    grand_total=0
    order_data=[]
    for order in orders:
        total_price=order.food.item_proce*order.quantity
        grand_total+=total_price
        order_data.append({
            "food":order.food,
            "quantity":order.quantity,
            "total_price":total_price,
        })
    return render(request,'invoice.html',{'order_number':id,
                                     'order_data':order_data,
                                    'address':orderAddres,
                                     'grand_total':grand_total,
                                      "orders":orders })
  
@api_view(['GET'])
def get_user_profile(request,userId):
     user=User.objects.get(id=userId)
     try:
        serializer=Userserialiser(user)
        print(serializer.data)
        return Response(serializer.data)
     except Exception as e:
        
         return Response("Enternale server error")
     
@api_view(['PUT'])
def user_update(request,userId):
     user=User.objects.get(id=userId)
     serializer=Userserialiser(user,data=request.data,partial=True)
     if serializer.is_valid():
        serializer.save()
        return Response({"message":"Profile updated successfully"},status=200)
     return Response(serializer.error,status=400)
     

@api_view(['POST'])
def change_password(request, userId):
   crtpass=request.data.get("currentpassword")
   newpass=request.data.get("newPassword")
   print(crtpass,"  ",newpass)
   user=User.objects.get(id=userId)
   if not check_password(crtpass,user.password):
       return Response({'message':"current password wrong"},status=400)
   user.password=make_password(newpass)
   user.save()
   return Response({'message':"change password successfully!"},status=201)

#order not confirmed status
@api_view(['GET'])
def orderNotconfirmed(request):
    orders=OrderAddres.objects.filter(order_final_status__isnull=True).order_by('-order_time')
    serializer=OrderSummarySerializer(orders,many=True)
    return Response(serializer.data)


@api_view(['GET'])
def orderconfirmed(request):
    orders=OrderAddres.objects.filter(order_final_status="Order Confirmed").order_by('-order_time')
    serializer=OrderSummarySerializer(orders,many=True)
    return Response(serializer.data)
@api_view(['GET'])
def food_being_prepared(request):
    orders=OrderAddres.objects.filter(order_final_status="Food being Prepared").order_by('-order_time')
    serializer=OrderSummarySerializer(orders,many=True)
    return Response(serializer.data)

@api_view(['GET'])
def food_pickup(request):
    orders=OrderAddres.objects.filter(order_final_status="Food Pickup").order_by('-order_time')
    serializer=OrderSummarySerializer(orders,many=True)
    return Response(serializer.data)

@api_view(['GET'])
def food_delivered(request):
    orders=OrderAddres.objects.filter(order_final_status="Food Delivered").order_by('-order_time')
    serializer=OrderSummarySerializer(orders,many=True)
    return Response(serializer.data)

@api_view(['GET'])
def order_cancelled(request):
    orders=OrderAddres.objects.filter(order_final_status="Order Cancelled").order_by('-order_time')
    serializer=OrderSummarySerializer(orders,many=True)
    return Response(serializer.data)

@api_view(['GET'])
def all_orders(request):
    orders=OrderAddres.objects.all().order_by('-order_time')
    serializer=OrderSummarySerializer(orders,many=True)
    return Response(serializer.data)


from datetime import datetime
@api_view(['POST'])
def order_between_dates(request):
    from_date=request.data.get('from_date')
    to_date=request.data.get('to_date')
    status=request.data.get('status')
    orders=OrderAddres.objects.filter(order_time__date__range=(from_date,to_date))
    if status =="not_confirmed":
        orders=orders.filter(order_final_status__isnull=True)
    elif status!="all":
       orders= orders.filter(order_final_status=status)
    else:
        orders=orders.filter(order_final_status__isnull=True)
    print(orders)
    serializer=OrderSummarySerializer(orders,many=True)
    return Response(serializer.data,status=200)

#view order_detail
@api_view(['GET'])
def view_food_order(request,order_number):
    try:
       order_addres=OrderAddres.objects.select_related('user').get(order_number=order_number)
       ordered_food=Order.objects.filter(order_number=order_number).select_related("food")
       tracking=FoodTracking.objects.filter(order__order_number=order_number)   
    except Exception as e:
        print("error:",e)
        return Response({"error":"Something went wrong"},status=404) 
    
    return Response({
        'order':OrderDetailSerializer(order_addres).data,
       'food':OrderedFoodSerializer(ordered_food,many=True).data,
       'tracking':FoodTrackingSerializer(tracking,many=True).data
    })

## aupdate order status
@api_view(['POST'])
def update_order_status(request):
    order_number=request.data.get("order_number")
    new_status=request.data.get("status")
    remark=request.data.get("remark")
    try:
        address=OrderAddres.objects.get(order_number=order_number)
        order=Order.objects.filter(order_number=order_number).first()
        
        if not order:
            return Response({'error':"Order not found"},status=404)
        FoodTracking.objects.create(order=order,remark=remark,status=new_status,order_cancelled_by_user=False)
        address.order_final_status=new_status
        address.save()
        return Response({'message':"Order status updated successfully"},status=200)

    except OrderAddres.DoesNotExist:
        return Response({'error':"Invalid order number"},status=404)
       
#Search api
@api_view(['GET'])
def search_orders(request):
    query=request.GET.get('q','')
    if query:
       orders= OrderAddres.objects.filter(order_number__icontains=query)
    else:
        orders=""
    serializer= OrderSummarySerializer(orders,many=True)   
    return  Response(serializer.data,status=200)     

#update category
@api_view(['GET','PUT',"DELETE"])
def category_detail(request,id):
    try:
        category=Category.objects.get(id=id)
    except Category.DoesNotExist:
        return Response({"error":'Category not found'},status=404)
    if request.method=="GET":
        serializer=CategorySerializer(category)
        return Response(serializer.data)
    
    elif request.method=='PUT':
        serializer=CategorySerializer(category,data=request.data)  
        if serializer.is_valid():
           serializer.save()
           return Response({"message":"Category updated successfully"},status=200)   
    elif request.method=="DELETE":
        category.delete()
        return Response({"message":"Category delete successfully"},status=200)

@api_view(['DELETE'])
def food_delete(request,id):
    try:
        food_item=Food.objects.get(id=id)
        food_item.delete()
        return Response({"message":"Food deleted successfully"},status=200)
    except Food.DoesNotExist:
        return Response({"error":"Category Not Found"},status=404)
    

@api_view(['GET','PUT'])
@parser_classes([MultiPartParser,FormParser])
def edit_food(request,id):
    try:
        food=Food.objects.get(id=id)
    except Food.DoesNotExist:
        return Response({"error":'food item not found'},status=404)
    if request.method=="GET":
        serializer=FoddSerializer(food)
        return Response(serializer.data)
    
    elif request.method=='PUT':
        data=request.data.copy()
        if 'image' not in request.FILES:
            data['image']=food.image
        if 'is_available' in data:
                data['is_available']=data['is_available'].lower()=='true'
        serializer=FoddSerializer(food,data=data,partial=True)  
        if serializer.is_valid():
           serializer.save()
           return Response({"message":"Food updated successfully"},status=200)   
        #get user list on the admin panel
@api_view(['GET'])
def users_detail(request):
    users=User.objects.all().order_by('-id')
    serializer=Userserialiser(users,many=True)
    return Response(serializer.data)

@api_view(['DELETE'])
def users_delete(request,id):
 try:
    user=User.objects.get(id=id)
    user.delete()
    return Response({"message":"User deleted successfully"},status=200)
 except User.DoesNotExist:
     return Response({"error":'user is deleted successfully'},status=404)    

from django.utils.timezone import now,timedelta
from django.db.models import Sum,F,DateField
@api_view(['GET'])
def dashboard_metrics(request):
    today=now().date()
    start_week=today-timedelta(days=today.weekday())
    start_month=today.replace(day=1)
    start_year=today.replace(month=1,day=1)
    def get_sales_total(start_date):
        paid_orders=PaymentDetail.objects.filter(payment_date__gte=start_date).values_list("order_number",flat=True)
        total=Order.objects.filter(order_number__in=paid_orders).annotate(
            total_price=F('quantity')*F('food__item_proce')
        ).aggregate(sale_amount=Sum("total_price"))['sale_amount'] or 0.0
        return round(total,2)
    data={
        "total_orders":OrderAddres.objects.count(),
        "new_orders":OrderAddres.objects.filter(order_final_status__isnull=True).count(),
        "confirmed_orders":OrderAddres.objects.filter(order_final_status="Order Confirmed").count(),
        "food_preparing":OrderAddres.objects.filter(order_final_status="Food being Prepared").count(),
         "food_pickup":OrderAddres.objects.filter(order_final_status="Food Pickup").count(),
         "food_delivered":OrderAddres.objects.filter(order_final_status="Food Delivered").count(),
         "cancelled_orders":OrderAddres.objects.filter(order_final_status="Order Cancelled").count(),
         "total_users":OrderAddres.objects.all().count(),
          "total_categories":Category.objects.all().count(),
         "today_sales":get_sales_total(today),
          "week_sales":get_sales_total(start_week),
          "month_sales":get_sales_total(start_month),
          "year_sales":get_sales_total(start_year),
          "total_review":Review.objects.count(),
          "total_wishlists":Wishlist.objects.count()

    }
    return Response(data)
 

from decimal import Decimal
from collections import defaultdict
from django.db.models.functions import TruncMonth,Coalesce,TruncWeek
from django.utils.timezone import now,timedelta
from django.db.models import Sum,F,DateField
@api_view(['GET'])
def monthly_sales_summary(request):
    #step 1 pre-order total=Sum(quantity*price)
    orders=(Order.objects.filter(is_order_placed=True)
                            .values("order_number")
                            .annotate(total_price=Coalesce(Sum(F('quantity')*F('food__item_proce')),Decimal("0.0") )))
    # step 2:
    
    order_price_map={ o['order_number']:o['total_price'] for o in orders  }
    # step 3 moth resolve
   
    addresses=(
        OrderAddres.objects.filter(order_number__in=order_price_map.keys())
        .annotate(month=TruncMonth('order_time'))
        .values("month","order_number")
    )
    month_totals=defaultdict(lambda:Decimal("0.0"))
    for addr in addresses:
        label=addr['month'].strftime("%B")
        month_totals[label]+=order_price_map.get(addr['order_number'],Decimal(0.00))
        
    result=[{"month":m,"sales":total} for m,total in month_totals.items()] 
    return Response(result)
    
@api_view(['GET'])
def top_selling_foods(request):
    #step 1 pre-order total=Sum(quantity*price)
    top_foods=(Order.objects.filter(is_order_placed=True)
                            .values("food__item_name")
                            .annotate(total_sold=Sum("quantity")  ).order_by('-total_sold')[:5])
    
    return Response(top_foods)
   
 # weekly salse

@api_view(['GET'])
def weekly_sales_summary(request):
    #step 1 pre-order total=Sum(quantity*price)
    orders=(Order.objects.filter(is_order_placed=True)
                            .values("order_number")
                            .annotate(total_price=Coalesce(Sum(F('quantity')*F('food__item_proce')),Decimal("0.0") )))
    # step 2:
    
    order_price_map={ o['order_number']:o['total_price'] for o in orders  }
    # step 3 moth resolve
   
    addresses=(
        OrderAddres.objects.filter(order_number__in=order_price_map.keys())
        .annotate(Week=TruncWeek('order_time'))
        .values("Week","order_number")
    )
    week_totals=defaultdict(lambda:Decimal("0.0"))
    for addr in addresses:
        label=addr['Week'].strftime("Week %W")
        week_totals[label]+=order_price_map.get(addr['order_number'],Decimal(0.00))
        
    result=[{"Week":w,"sales":total} for w,total in week_totals.items()] 
    return Response(result)

#weekly user Registrations
from django.db.models import Count
@api_view(['GET'])
def weekly_user_registrations(request):
    
      data=(User.objects
            .annotate(week=TruncWeek("reg_date"))
            .values('week')
            .annotate(new_users=Count('id'))
            .order_by('week')
            )
      result=[{"week":entry["week"].strftime('week %W'),"New_users":entry['new_users']} for entry in data]
      return Response(result)

#wishlist api start
@api_view(['POST'])
def add_to_wishlist(request):
    user_id=request.data.get('user_id')
    food_id=request.data.get("food_id")
    
    obj,created= Wishlist.objects.get_or_create(user_id=user_id,food_id=food_id)
    if created:
        return Response({"message":"Added to whishlist"},status=201)
    else:
        return Response({"message":"Already in whishlist"},status=400)

@api_view(['POST'])
def remove_to_wishlist(request):
    user_id=request.data.get('user_id')
    food_id=request.data.get("food_id")
    
    try:
        Wishlist.objects.get(user_id=user_id,food_id=food_id).delete()
        return Response({"message":"Remove from wishlist"},status=200)
    except Wishlist.DoesNotExist: 
        return Response({"message":"Item not found in wishlist"},status=404)   
    
@api_view(['GET'])
def get_wishlist(request,user_id):
   wishlist_items=Wishlist.objects.filter(user_id=user_id)
 
   serializer=WishlistSerializer(wishlist_items,many=True)
   return Response(serializer.data)

#get tracking data
@api_view(['GET'])
def track_order(request,order_number):
   sample_order= Order.objects.filter(order_number=order_number,is_order_placed=True).first()
   
   if  sample_order is  None:
       return Response({"message":"Order not found or not yet placed."},status=404)
   tracking_entries=FoodTracking.objects.filter(order=sample_order)
   
   serializer=FoodTrackingSerializer(tracking_entries,many=True)
   return Response(serializer.data)



@api_view(['POST'])
def cancel_order(request,order_number):
    remark=request.data.get('remark')
    food_id=request.data.get("food_id")
    address=OrderAddres.objects.get(order_number=order_number)
    sample_order=Order.objects.filter(order_number=order_number).first()
    FoodTracking.objects.create(
        order=sample_order,
        remark=remark,
        status="Order Cancelled",
        order_cancelled_by_user=True
    )
    address.order_final_status="Order Cancelled"
    address.save()
    return Response({"message":"Order Cancelled successfylly"},status=200)

# add code start herere
@api_view(['POST'])
def reviews_add(request,foodId):               
    user_id=request.data.get('user_id')
    rating=request.data.get('rating')
    comment=request.data.get('comment')  
    try:
       user= User.objects.get(id=user_id)
       food=Food.objects.get(id=foodId)
    except (User.DoesNotExist,Food.DoesNotExist): 
        return Response({"message":"User or Food not Found"},status=404)  
    Review.objects.create(user=user,food=food,rating=rating,comment=comment)
    return Response({"message":"Review Submitted"},status=201)

@api_view(['GET'])
def food_reviews(request,foodId):
    userId=request.data.get('userId')
    print(userId)
    reviews=Review.objects.filter(food_id=foodId).order_by('-created_at')
    serializer=ReviewSerializer(reviews,many=True)
    
    return Response(serializer.data)


@api_view(['DELETE','PUT'])
def review_detail(request,editId):
    try:
      reviews=Review.objects.get(id=editId)  
    except Review.DoesNotExist:
        return Response({"message":"Review not Found"},status=404)
    if request.method=='DELETE':
        reviews.delete()
        return Response({"message":"Review deleted"},status=200)
    if request.method=='PUT':
        data={"rating":request.data.get('rating',reviews.rating),
              "comment":request.data.get("comment",reviews.comment)}
        serializer= ReviewSerializer(reviews,data=data,partial=True)
       
        if serializer.is_valid():
            serializer.save()
            return Response({"message":"Review Updated"},status=200)
        return Response(serializer.errors,status=400)
from django.db.models import Count ,Avg        
@api_view(['GET'])
def food_rating_summary(request,food_id):
   reviews=Review.objects.filter(food_id=food_id)
   rating_summary = reviews.values('rating').annotate(count=Count('rating')).order_by('-rating')
   average= reviews.aggregate(average=Avg('rating'))["average"]or 0
   total_reviews=reviews.count()
   return Response({
       'average':round(average,1),
       'total_reivews':total_reviews,
       'breakdown':{ entry['rating']:entry['count'] for entry in rating_summary}
   })

@api_view(['GET'])
def all_reviews(request):
    reviews=Review.objects.select_related('user','food').order_by('-created_at')
    serializer=ReviewSerializer(reviews,many=True)
    return Response(serializer.data)

@api_view(['DELETE'])
def delete_review(request,id):
  try:  
    reviews=Review.objects.get(id=id)
    reviews.delete()
    return Response({"message":"Review deleted successfully"},status=200)
  except Review.DoesNotExist:
      return Response({"message":"Review not found"},status=404)
      
