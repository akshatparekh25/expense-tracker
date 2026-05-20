from django.urls import path
from . import views


app_name = 'expenses'


urlpatterns = [
path('', views.index, name='index'),
path('expenses/', views.expense_list, name='expense_list'),
path('expenses/add/', views.expense_create, name='expense_add'),
path('expenses/<int:pk>/edit/', views.expense_edit, name='expense_edit'),
path('expenses/<int:pk>/delete/', views.expense_delete, name='expense_delete'),


# categories
path('categories/', views.category_list, name='category_list'),
path('categories/add/', views.category_create, name='category_add'),
path('categories/<int:pk>/edit/', views.category_edit, name='category_edit'),
path('categories/<int:pk>/delete/', views.category_delete, name='category_delete'),


# auth
path('accounts/login/', views.login_view, name='login'),
path('accounts/signup/', views.signup_view, name='signup'),
path('accounts/logout/', views.logout_view, name='logout'),
]