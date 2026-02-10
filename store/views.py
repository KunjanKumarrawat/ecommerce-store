from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from .models import Order, OrderItem, Product


def _get_cart(session):
    return session.setdefault("cart", {})


def product_list(request: HttpRequest) -> HttpResponse:
    products = Product.objects.all()
    return render(request, "store/product_list.html", {"products": products})


def product_detail(request: HttpRequest, pk: int) -> HttpResponse:
    product = get_object_or_404(Product, pk=pk)
    return render(request, "store/product_detail.html", {"product": product})


def cart_detail(request: HttpRequest) -> HttpResponse:
    cart = _get_cart(request.session)
    cart_items = []
    total = Decimal("0.00")

    for product_id, item in cart.items():
        product = get_object_or_404(Product, pk=product_id)
        quantity = item["quantity"]
        line_total = product.price * quantity
        total += line_total
        cart_items.append(
            {
                "product": product,
                "quantity": quantity,
                "line_total": line_total,
            }
        )

    return render(
        request,
        "store/cart_detail.html",
        {"cart_items": cart_items, "total": total},
    )


def cart_add(request: HttpRequest, pk: int) -> HttpResponse:
    product = get_object_or_404(Product, pk=pk)
    cart = _get_cart(request.session)
    item = cart.get(str(product.pk), {"quantity": 0})
    item["quantity"] += 1
    cart[str(product.pk)] = item
    request.session.modified = True
    messages.success(request, f"Added {product.name} to cart.")
    return redirect("cart_detail")


def cart_remove(request: HttpRequest, pk: int) -> HttpResponse:
    cart = _get_cart(request.session)
    cart.pop(str(pk), None)
    request.session.modified = True
    messages.info(request, "Item removed from cart.")
    return redirect("cart_detail")


@login_required
def checkout(request: HttpRequest) -> HttpResponse:
    cart = _get_cart(request.session)
    if not cart:
        messages.error(request, "Your cart is empty.")
        return redirect("product_list")

    if request.method == "POST":
        full_name = request.POST.get("full_name", "")
        email = request.POST.get("email", "")
        address = request.POST.get("address", "")
        city = request.POST.get("city", "")
        postal_code = request.POST.get("postal_code", "")

        order = Order.objects.create(
            user=request.user,
            full_name=full_name,
            email=email,
            address=address,
            city=city,
            postal_code=postal_code,
            paid=True,  # In a real app you'd integrate a payment gateway
        )

        for product_id, item in cart.items():
            product = get_object_or_404(Product, pk=product_id)
            quantity = item["quantity"]
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=product.price,
            )

        # clear cart
        request.session["cart"] = {}
        request.session.modified = True

        messages.success(request, "Order placed successfully!")
        return redirect("order_confirmation", order_id=order.pk)

    return render(request, "store/checkout.html")


@login_required
def order_confirmation(request: HttpRequest, order_id: int) -> HttpResponse:
    order = get_object_or_404(Order, pk=order_id, user=request.user)
    return render(request, "store/order_confirmation.html", {"order": order})


def register(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful. You are now logged in.")
            return redirect("product_list")
    else:
        form = UserCreationForm()
    return render(request, "registration/register.html", {"form": form})
