from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),

    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('dashboard/', views.dashboard_router, name='dashboard'),

    path('user/dashboard/', views.user_dashboard, name='user_dashboard'),
    path('user/books/', views.books_list, name='books_list'),
    path('user/my-books/', views.my_books, name='my_books'),
    path('user/profile/', views.profile_view, name='profile'),

    path('adminpanel/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('adminpanel/books/', views.manage_books, name='manage_books'),
    path('adminpanel/books/add/', views.add_book, name='add_book'),
    path('adminpanel/books/edit/<int:pk>/', views.edit_book, name='edit_book'),
    path('adminpanel/books/delete/<int:pk>/', views.delete_book, name='delete_book'),
    path('adminpanel/issue/', views.issue_book, name='issue_book'),
    path('adminpanel/return/<int:pk>/', views.return_book, name='return_book'),
]