from turtle import st

from django.shortcuts import render
from django.shortcuts import redirect
from django.http import JsonResponse
from django.core.mail import send_mail
import random
from django.conf import settings
from sslcommerz_lib import SSLCOMMERZ 
from django.views.decorators.csrf import csrf_exempt
from django.urls import reverse
from .models import Payment


# Create your views here.

def landpage(request):
    return render(request,'option.html')


def email_send(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        send_email_now(email)
        # return JsonResponse({'status':'sucess','message':'email sent sucessfully'})  

    return render(request,'emailsend.html')

def send_email_now (email):
    otp = random.randint(100000, 999999)
    subject = 'Test Email from Django '
    message = f'This is the test email, your otp is:{otp} '
    from_email = settings.EMAIL_HOST_USER
    recipient_list = [email]
    send_mail(subject,message,from_email,recipient_list)


def pyment(request):
    if request.method == 'POST':

        email = request.POST.get('email')
        amount = request.POST.get('amount')
        reference = request.POST.get('reference')

        request.session['payment_email'] = email

        tran_id = random.randint(100000,999999)

        settings = {
            'store_id':'cozem6a05bed6a1478',
            'store_pass':'cozem6a05bed6a1478@ssl',
            'issandbox': True
        }

        sslcommez = SSLCOMMERZ(settings)

        post_body = {
            'total_amount' : amount,
            'currency' : "BDT",
            'tran_id' : tran_id,

            'success_url' :request.build_absolute_uri(reverse('pysuccess')) + f'?email={email}',

            'fail_url' : request.build_absolute_uri(reverse('pyfail')) + f'?email={email}',

            'cancel_url' : request.build_absolute_uri(reverse('pycancle')) + f'?email={email}',

            'emi_option' : 0,
            'cus_name' : "test",
            'cus_email' : email,
            'cus_phone' : "01700000000",
            'cus_add1' : "customer address",
            'cus_city' : "Dhaka",
            'cus_country' : "Bangladesh",
            'shipping_method' : "NO",
            'multi_card_name' : "",
            'num_of_item' : 1,
            'product_name' : "Test",
            'product_category' : "Test Category",
            'product_profile' : "general",
        }

        response = sslcommez.createSession(post_body)

        return redirect(response['GatewayPageURL'])

    return render(request,'pyment.html')



    

def send_payment_email(email, tran_id, amount, status):

    from_email = settings.EMAIL_HOST_USER
    recipient_list = [email]

    if status == 'success':
        subject = 'Payment Successfully Processed'
        message = f'Transaction ID: {tran_id}\nAmount Paid: {amount} BDT'

    elif status == 'fail':
        subject = 'Payment Failed'
        message = f'Transaction ID: {tran_id}\nAmount: {amount} BDT\nPlease try again.'

    else:
        subject = 'Payment Cancelled'
        message = f'Transaction ID: {tran_id}\nAmount: {amount} BDT\nPayment was cancelled.'

    send_mail(
    subject,
    message,
    from_email,
    recipient_list,
    fail_silently=False
)
    '''   
    print(subject)
    print(from_email)
    print(message)
    print(recipient_list)
    print(subject)
    print(from_email)
    print(message)
    print(recipient_list)
    '''

    

@csrf_exempt
def pysuccess(request):

    email = request.GET.get('email')

    if request.method == 'POST':
        tran_id = request.POST.get('tran_id')
        amount = request.POST.get('amount')
        
        Payment.objects.create(
            email = email,
            amount = amount,
            tran_id = tran_id,
            status = 'success',
        )
        '''
        print(email)
        print(tran_id)
        print(amount)
        '''
        send_payment_email(email, tran_id, amount, status='success')

    return render(request, 'pysuccess.html')



@csrf_exempt
def pyfail(request):
    email = request.GET.get('email')
    # email = request.session.get('payment_email')

    if request.method == 'POST':
        tran_id = request.POST.get('tran_id')
        amount = request.POST.get('amount')

        Payment.objects.create(
            email = email,
            amount = amount,
            tran_id = tran_id,
            status = 'fail'
            
        )
        send_payment_email(email, tran_id, amount, status='fail')  # 
    return render(request, 'pyfail.html')


@csrf_exempt
def pycancle(request):
    if request.method == 'POST':
        email = request.POST.get('cus_email')
        tran_id = request.POST.get('tran_id')
        amount = request.POST.get('amount')
        send_payment_email(email, tran_id, amount, status='cancel')  # ← must be here
    return render(request, 'pycancle.html')
