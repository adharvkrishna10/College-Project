from django.urls import path
from .views import *

urlpatterns = [
    path('',user_login,name="user_login"),
    path('register',user_register,name="user_register"),
    path('home',home,name="home"),
    path('logout_view/', logout_view, name='logout_view'),
    path('admin_home',admin_home,name="admin_home"),
    path('all_users',all_users,name="all_users"),
    path('delete-user/<int:user_id>/', delete_user, name='delete_user'),

    ]


