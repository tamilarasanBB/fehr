from django.urls import path
from .views import *

urlpatterns = [

   path('delegate-record/<pk>/<app_name>/<model_name>/<url>/', delegate_record, name="delegate_record"),     
   path('un-authorized-return/<app_name>/<model_name>/<url>/', unauthorized_return, name="unauthorized_return"),
   path('get_data/', get_data, name='get_data'),

   path('search_filter/<int:pk>/<str:function_name>/<str:app_name>/', search_filter, name='search_filter'),
   path('delete_filter/<int:pk>/<str:function_name>/',delete_filter,name='delete_filter'),
]

