from django.http import JsonResponse
from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect
import json
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages, auth
from account.models import User

def register_view(request):
    if request.method == 'GET':
        return render(request, 'account/register.html', {'roles': User.ROLE_CHOICES})

    elif request.method == 'POST':
        try:
            first_name: str = request.POST.get("first_name")
            last_name: str = request.POST.get("last_name")
            username: str = request.POST.get("username")
            email: str = request.POST.get("email")
            password: str = request.POST.get("password")
            conf: str = request.POST.get("confirm_password")
            role: str = request.POST.get("role")   
            
            # Check for existing email or username
            if User.objects.filter(email=email).exists():
                return JsonResponse({'error': 'Email already exists!'}, status=400)

            if User.objects.filter(username=username).exists():
                return JsonResponse({'error': 'Username already exists!'}, status=400)

            if password != conf:
                return JsonResponse({'error': 'Passwords do not match!'}, status=400)

            if len(password) < 8:
                return JsonResponse({'error': 'Password must be at least 8 characters long'}, status=400)

            # Create user
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                role=role
            )
            return JsonResponse({
                'success': True,
                'message': 'Registration successful!',
                'redirect_url': '/account/login_view/'
            })
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON data received'}, status=400)
        except Exception as e:
            print("Error:", str(e))
            return JsonResponse({'error': 'Something went wrong on the server.'}, status=500)
    return JsonResponse({'error': 'Invalid HTTP method'}, status=405)

def login_view(request):
    if request.method == 'GET':
        return render(request, 'account/login.html')

    elif request.method == 'POST':
        try:
            email = request.POST.get("email")
            password = request.POST.get("password")

            user = authenticate(request, username=email, password=password)
            if user is None:
                return JsonResponse({'status': 'error', 'message': 'Invalid credentials'}, status=401)

            login(request, user)

            response = JsonResponse({
                "status": "success",
                "redirect_url": "/account/dashboard/"
            })
            return response
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'status': 'error', 'message': 'Invalid HTTP method'}, status=405)

# def logout_view(request):   
#     if request.method == 'POST':
#         # Here you would typically clear the session or token for the user
#         return JsonResponse({
#             'success': True,
#             'message': 'Logout successful!',
#             'redirect_url': '/account/login_view/'  # Redirect to login page
#         })

#     return JsonResponse({'error': 'Invalid HTTP method'}, status=405)

def logout_view(request):
    auth.logout(request)
    return redirect("login_view")

def dashboard_view(request):
    if request.method == 'GET':
        if request.user.is_authenticated:
            return render(request, 'account/dashboard.html', {'user': request.user})
        else:
            return render(request, 'account/login.html', {'error': 'You must be logged in to view the dashboard.'})

    return JsonResponse({'error': 'Invalid HTTP method'}, status=405)
