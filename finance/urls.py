from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('signup/', views.signup, name='signup'),
    path('logout/', views.signout, name='logout'),
    path('login/', views.signin, name='login'),
    path('finance/', views.finance, name='finance'),
    path('opening_money/', views.opening_balance, name='opening_balance'),
    path('add_movement/', views.add_movement, name='add_movement'),
    path('movements/', views.movement_list, name='movement_list'),
    path('movements/<int:movement_id>/', views.movement_detail, name='movement_detail'),
    path('movements/<int:movement_id>/update/', views.update_movement, name='update_movement'),
    path('movements/<int:movement_id>/delete/', views.delete_movement, name='delete_movement'),
    
]
