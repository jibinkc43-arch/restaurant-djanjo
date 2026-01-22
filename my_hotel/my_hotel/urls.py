from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static

from members.views import (
    IndexView, RegisterPage, LoginPage, UserHome,
    AdminLoginPage, AdminDashboardView, AdminUserAddView,
    AdminUserEditView, AdminUserDeleteView,
    AdminMenuView, EditMenuView, DeleteMenuView, MenuPageView,CartView,PaymentView,AdminOrderList,order_success,UserOrdersView
)

urlpatterns = [
    # ----------------- User Side -----------------
    path('', IndexView.as_view(), name='index'),
    path('register/', RegisterPage.as_view(), name='register'),
    path('login/', LoginPage.as_view(), name='login'),
    path('home/', UserHome.as_view(), name='user_home'),
    path('menu/', MenuPageView.as_view(), name='menu'),

    # ----------------- Admin Side -----------------
    path('admin-login/', AdminLoginPage.as_view(), name='admin_login'),
    path('admin-dashboard/', AdminDashboardView.as_view(), name='admin_dashboard'),

    # Admin user management
    path('admin-users/', AdminUserAddView.as_view(), name='admin_add_user'),
    path('admin-users/edit/<int:pk>/', AdminUserEditView.as_view(), name='admin_edit_user'),
    path('admin-users/delete/<int:pk>/', AdminUserDeleteView.as_view(), name='admin_delete_user'),

    # Admin menu management
    path('admin-menu/', AdminMenuView.as_view(), name='admin_menu'),
    path('admin-menu/edit/<int:id>/', EditMenuView.as_view(), name='edit_menu'),
    path('admin-menu/delete/<int:id>/', DeleteMenuView.as_view(), name='delete_menu'),

    # Default Django admin
    path('admin/', admin.site.urls),



     path('cart/', CartView.as_view(), name='cart'),
      path('payment/', PaymentView.as_view(), name='payment'),
    path('order-success/', order_success, name='order_success'),
     path('admin-orders/', AdminOrderList.as_view(), name='admin_orders'),
     path("my-orders/", UserOrdersView.as_view(), name="user_orders"),
     

]

# Serve media files in development
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
