from django.urls import path
from .views import *



urlpatterns = [
    path('',landpage,name='landpage'),
    path('email/',email_send,name='email_send'),
    path('pyment/',pyment,name=('pyment')),
    path('pysuccess/',pysuccess,name=('pysuccess')),
    path('pyfail/',pyfail,name=('pyfail')),
    path('pycancle/',pycancle,name=('pycancle')),

   
]
