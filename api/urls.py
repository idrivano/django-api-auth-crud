from django.urls import path

from api.views import *


urlpatterns = [
    path('products/<int:id>/available/', apiAvailable, name='product-available'),

    # Category URL
    path('categories/', ApiCategory.as_view(), name='category-list'),
    path('categories/create/', ApiCategory.as_view(), name='category-create'),
    path('categories/<int:id>/', ApiCategory.as_view(), name='category-detail'),
    path('categories/<int:id>/update/', ApiCategory.as_view(), name='category-update'),
    path('categories/<int:id>/delete/', ApiCategory.as_view(), name='category-delete'),

    # Products URL
    path('products/', ApiProduct.as_view(), name='product-list'),
    path('products/create/', ApiProduct.as_view(), name='product-create'),
    path('products/<int:id>/', ApiProduct.as_view(), name='product-detail'),
    path('products/<int:id>/update/', ApiProduct.as_view(), name='product-update'),
    path('products/<int:id>/delete/', ApiProduct.as_view(), name='product-delete'),
]