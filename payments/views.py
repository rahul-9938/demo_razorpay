# views.py
from django.shortcuts import render
import razorpay
import time
import requests.exceptions
from django.http import JsonResponse

from demo_razorpay import settings
from orders.models import Order
from payments.models import Payment

# Razorpay client initialization
client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

def payment_view(request):
    return render(request, 'payments/payment.html')

def create_order(request):
    if request.method == 'POST':
        try:
            amount: int = int(request.POST.get("amount")) * 100  # Convert to paise
            print("Amount received: ", amount)

            if not amount or amount <= 0:
                return JsonResponse({"error": "Invalid amount provided."})
            
            order_data = {
                "amount": amount,
                "currency": "INR",
                "payment_capture": True
            }

            for _ in range(3):  # Retry 3 times if rate limit error occurs
                try:
                    order_response = client.order.create(order_data)            # Create order on Razorpay
                    print("Order response: ", order_response)
                    break
                except razorpay.errors.RazorpayError as e:
                    print("Error creating order: ", str(e))
            
            # Ensure order_response contains the necessary data
            if 'id' not in order_response:
                return JsonResponse({"error": "Failed to create Razorpay order."})
            
            # Save the Razorpay order_id in the database
            order = Order.objects.create(
                user=request.user,
                total_price=amount / 100,
                razorpay_order_id=order_response['id']
            )
            
            Payment.objects.create(
                user=request.user,
                order=order,
                amount=amount / 100,
                payment_method='Razorpay',
                status='Pending',
                transaction_id=order_response['id']
            )
            # Return Order Details to Frontend
            return JsonResponse({
                "order_id": order_response['id'],
                "key": settings.RAZORPAY_KEY_ID,
                "amount": amount
            })
        except Exception as e:
            return JsonResponse({"error": str(e)})
    return JsonResponse({"error": "Invalid request"})


def verify_payment(request):
    if request.method == "POST":
        try:
            data = request.POST
            print("Received Data: ", data)
            razorpay_order_id = data.get("razorpay_order_id")
            razorpay_payment_id = data.get("razorpay_payment_id")
            razorpay_signature = data.get("razorpay_signature")

            if not (razorpay_order_id and razorpay_payment_id and razorpay_signature):
                return JsonResponse({"error": "Missing required payment details."})

            # Verifying the payment using Razorpay
            params_dict = {
                "razorpay_order_id": razorpay_order_id,
                "razorpay_payment_id": razorpay_payment_id,
                "razorpay_signature": razorpay_signature,
            }
            
            # Validate payment signature
            try:
                client.utility.verify_payment_signature(params_dict)
                print("Payment verification successful!")

                # Find the specific payment record and update its status
                payment = Payment.objects.get(transaction_id=razorpay_order_id)
                payment.status = 'Completed'
                payment.is_paid = True
                payment.save()

                return JsonResponse({"success": True, "message": "Payment verified successfully!"})
            except razorpay.errors.SignatureVerificationError:
                print("Signature verification failed!")
                return JsonResponse({"error": "Invalid payment signature."})

        except Exception as e:
            print("Error:", str(e))
            return JsonResponse({"error": str(e)})
    return JsonResponse({"error": "Invalid request method"})