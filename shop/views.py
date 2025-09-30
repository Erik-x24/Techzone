from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpRequest, HttpResponse
from django.urls import reverse
from .models import Category, Product


def home(request: HttpRequest) -> HttpResponse:
    selected_slug = request.GET.get("cat")
    categories = Category.objects.all()
    selected_category = None
    if selected_slug:
        selected_category = get_object_or_404(Category, slug=selected_slug)

    if selected_category:
        products = Product.objects.filter(category=selected_category)
    else:
        products = Product.objects.all()

    context = {
        "categories": categories,
        "selected_category": selected_category,
        "products": products,
    }
    return render(request, "shop/home.html", context)


def product_detail(request: HttpRequest, slug: str) -> HttpResponse:
    product = get_object_or_404(Product, slug=slug)
    return render(request, "shop/product_detail.html", {"product": product})


def cart_view(request: HttpRequest) -> HttpResponse:
    cart = request.session.get("cart", {})
    product_ids = list(cart.keys())
    products = Product.objects.filter(id__in=product_ids)
    items = []
    total = 0
    for product in products:
        quantity = int(cart.get(str(product.id), 0))
        line_total = product.price * quantity
        total += line_total
        items.append({"product": product, "quantity": quantity, "line_total": line_total})
    return render(request, "shop/cart.html", {"items": items, "total": total})


def cart_add(request: HttpRequest, product_id: int):
    cart = request.session.get("cart", {})
    key = str(product_id)
    cart[key] = int(cart.get(key, 0)) + 1
    request.session["cart"] = cart
    return redirect(request.META.get("HTTP_REFERER", reverse("shop:home")))


def cart_remove(request: HttpRequest, product_id: int):
    cart = request.session.get("cart", {})
    key = str(product_id)
    if key in cart:
        if cart[key] > 1:
            cart[key] -= 1
        else:
            del cart[key]
    request.session["cart"] = cart
    return redirect("shop:cart")

# Create your views here.
