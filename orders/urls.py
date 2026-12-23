from django.urls import path
from .views import OrderCreateView, OrderListView, OrderDetailView, OrderCancelView, SellerOrderListView, SellerOrderStatusUpdateView

urlpatterns = [
    path('create/', OrderCreateView.as_view(), name='order-create'),
    path('', OrderListView.as_view(), name='order-list'),
    path('<int:order_id>/', OrderDetailView.as_view(), name='order-detail'),
    path('<int:order_id>/cancel/', OrderCancelView.as_view(), name='order-cancel'),
    path('seller/', SellerOrderListView.as_view(), name='seller-order-list'),
    path('<int:order_id>/seller/status/', SellerOrderStatusUpdateView.as_view(), name='seller-order-status-update'),
    

]