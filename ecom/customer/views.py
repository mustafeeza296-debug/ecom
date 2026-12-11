import json
import re
from django.contrib.auth.hashers import check_password
from django.contrib.auth import login

from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_protect
from django.db import IntegrityError, transaction
from django.contrib.auth.hashers import make_password

from .models import Customer
from django.shortcuts import render

def register_page(request):
    return render(request, "customer/register.html")

def login_page(request):
    return render(request, "customer/login.html")

@require_POST
@csrf_protect
def register_api(request):

    # Step 1: Read JSON data sent by frontend
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({
            "status": "error",
            "message": "Invalid JSON data"
        }, status=400)

    # Step 2: Extract fields
    username = str(data.get("username", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = data.get("password", "")

    # Step 3: Validate required fields
    if not username or not email or not password:
        return JsonResponse({
            "status": "error",
            "message": "All fields are required"
        }, status=400)

    # Step 4: Validate email
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return JsonResponse({
            "status": "error",
            "message": "Invalid email address"
        }, status=400)

    # Step 5: Validate password
    if len(password) < 8:
        return JsonResponse({
            "status": "error",
            "message": "Password must contain at least 8 characters"
        }, status=400)

    # Step 6: Hash password
    hashed_password = make_password(password)

    # Step 7: Save customer
    try:
        with transaction.atomic():
            customer = Customer.objects.create(
                username=username,
                email=email,
                password=hashed_password
            )

    except IntegrityError:
        return JsonResponse({
            "status": "error",
            "message": "Email already registered"
        }, status=409)

    # Step 8: Prepare response
    return JsonResponse({
        "status": "success",
        "message": "Registration completed successfully",
        "customer": {
            "id": customer.id,
            "username": customer.username,
            "email": customer.email
        }
    }, status=201)


@require_POST
@csrf_protect
def login_api(request):

    # 1. Read JSON request body
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({
            "status": "error",
            "message": "Invalid JSON data"
        }, status=400)

    # 2. Ensure JSON contains an object
    if not isinstance(data, dict):
        return JsonResponse({
            "status": "error",
            "message": "Invalid request data"
        }, status=400)

    # 3. Extract and normalize input
    email = data.get("email", "")
    password = data.get("password", "")

    if not isinstance(email, str) or not isinstance(password, str):
        return JsonResponse({
            "status": "error",
            "message": "Invalid email or password"
        }, status=400)

    email = email.strip().lower()

    # 4. Validate mandatory fields
    if not email or not password:
        return JsonResponse({
            "status": "error",
            "message": "Email and password are required"
        }, status=400)

    # 5. Validate email format
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return JsonResponse({
            "status": "error",
            "message": "Invalid email address"
        }, status=400)

    # 6. Fetch customer from PostgreSQL
    customer = Customer.objects.filter(email=email).first()

    # 7. Authenticate password
    if customer is None or not check_password(password, customer.password):
        return JsonResponse({
            "status": "error",
            "message": "Invalid email or password"
        }, status=401)

    # 8. Create a session after successful authentication
    request.session.cycle_key()
    request.session["customer_id"] = customer.id

    # 9. Return success response
    return JsonResponse({
        "status": "success",
        "message": "Login successful",
        "customer": {
            "id": customer.id,
            "username": customer.username,
            "email": customer.email
        }
    }, status=200)
