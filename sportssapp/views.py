from django.http import JsonResponse
from django.shortcuts import render,redirect,get_object_or_404
from .models import *
from django.contrib import messages
from .models import Products, Catagory,Favourite,Cart
from .forms import CustomUserForm
from django.contrib.auth import authenticate,login,logout
import json
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse



def home(request):
    products= Products.objects.filter( trending=1)  
    return render(request,"Home.html",{"products": products})




def addtocart(request):
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        if request.method == 'POST':
            if request.user.is_authenticated:
                try:
                    data = json.loads(request.body)
                    product_qty = int(data.get('product_qty', 1))
                    product_id = data.get('pid')

                    product = Products.objects.filter(id=product_id).first()
                    if not product:
                        return JsonResponse({'status': 'Invalid Product'}, status=400)

                    if Cart.objects.filter(user=request.user, product=product).exists():
                        return JsonResponse({'status': 'Product Already in Cart'}, status=200)

                    if product.quantity >= product_qty:
                        Cart.objects.create(user=request.user, product=product, product_qty=product_qty)
                        return JsonResponse({'status': 'Product added to cart'}, status=200)
                    else:
                        return JsonResponse({'status': 'Product Stock not available'}, status=200)
                except Exception as e:
                    return JsonResponse({'status': 'Error', 'message': str(e)}, status=400)
            else:
                return JsonResponse({'status': 'Login required to add to cart'}, status=401)
        else:
            return JsonResponse({'status': 'Only POST method allowed'}, status=405)
    else:
        return JsonResponse({'status': 'Invalid Access'},status=403)
    
@csrf_exempt
def add_to_fav(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            pid = data.get('pid')
            product = Products.objects.filter(id=pid).first()
            if not product:
                return JsonResponse({'status': 'Product not found'}, status=404)

            Favourite.objects.get_or_create(user=request.user, product=product)
            return JsonResponse({'status': 'Added to favorites'})
        except Exception as e:
            return JsonResponse({'status': str(e)}, status=500)
    return JsonResponse({'status': 'Invalid method'}, status=405)

def favviewpage(request):
    if request.user.is_authenticated:
        fav = Favourite.objects.filter(user=request.user)
        return render(request, "fav.html", {"fav": fav})  
    else:
        return redirect('/')


def remove_fav(request, fav_id):
    fav = get_object_or_404(Favourite, id=fav_id)
    fav.delete()
    return redirect('fav')

# def search_products(request):
#     query = request.GET.get('q', '')
#     products = Product.objects.filter(name__icontains=query) if query else []
#     return render(request, 'search_results.html', {'products': products, 'query': query})






def removecart(request, cid):
    cartitem = get_object_or_404(Cart, id=cid, user=request.user)
    cartitem.delete()
    return redirect('cart')  

def cart_page(request):
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user)
        return render(request, "cart.html", {"cart": cart})
    else:
        return redirect('login')  



def logout_page(request):
    logout(request)
    return redirect('/') 


def login_page(request):
    if request.user.is_authenticated:
        return redirect("/")
    else:
     if request.method=='POST':
        name=request.POST.get('username')
        pwd=request.POST.get('password')
        user=authenticate(request,username=name,password=pwd)
        if user is not None:
            login(request,user)
            messages.success(request,"Logged in Successfully")
            return redirect("/")
        else:  
            messages.error(request,"Invalid User Name or Password")
            return redirect("/login")   
    return render(request,"login.html")

def signup(request):
    form = CustomUserForm()
    if request.method =='POST':
        form=CustomUserForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request,"Registration Sucessful you can login now..!")
            return redirect('/login')
    return render(request, "signup.html", {'form': form})

def collection(request):
    categories = Catagory.objects.filter(status=0)  
    return render(request, 'collection.html', {'categories': categories})


def collectionsviews(request, name):
    category = Catagory.objects.filter(name=name, status=0).first()  
    if category:
        products = Products.objects.filter(Catagory=category, status=0)  
        return render(request, "product.html", {"products": products, "category_name": name})
    else:
        messages.warning(request, "No such Category Found")
        return redirect('collection')   
    
def product_detail(request,cname,pname):
   if(Catagory.objects.filter(name=cname,status=0)):
       if(Products.objects.filter(name=pname,status=0)):
           product = Products.objects.filter(name=pname,status=0).first()
           return render(request, "product_detail.html", {"product": product})
       else:
          messages.error(request,"No such catagory Found")
          return redirect("Collection")
   else:
       messages.error(request,"No such catagory Found")
       return redirect("Collection")
   



def checkout_page(request):
    item = request.session.get('checkout_item')
    if not item:
        # Optionally add a message or redirect
        return redirect('Home')
    
    return render(request, 'checkout.html', {'item': item})

def place_order(request):
    if request.method == 'POST':
        item = request.session.get('checkout_item')
        if not item:
            return redirect('Home')
        
        
        del request.session['checkout_item']
        
        
        return redirect('Home')
    else:
        return redirect('Home')

@csrf_exempt
def checkout_view(request):
    if request.method == 'POST':
        product_id = request.POST.get('pid')
        quantity = request.POST.get('qty')

        try:
            quantity = int(quantity)
            if quantity <= 0:
                raise ValueError
        except (ValueError, TypeError):
            return redirect('Home')

        product = get_object_or_404(Products, id=product_id)
        if product.quantity < quantity:
            return redirect('Home')

        request.session['checkout_item'] = {
            'product_id': product.id,
            'product_name': product.name,
            'quantity': quantity,
            'price': str(product.selling_price),
            'total': str(product.selling_price * quantity)
        }
        return redirect('checkout_page')

    return redirect('Home')