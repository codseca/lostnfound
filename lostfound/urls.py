# from django.urls import path
# from . import views

# urlpatterns = [
#     path('', views.item_list, name='item_list'),           # Home / list of items
#     path('add/', views.add_item, name='add_item'),        # Add new item
#     path('delete/<int:item_id>/', views.delete_item, name='delete_item'),  # Delete item
# ]
from django.urls import path
from . import views

urlpatterns = [
    path('', views.item_list, name='item_list'),
    path('add/', views.add_item, name='add_item'),
    path('delete/<int:item_id>/', views.delete_item, name='delete_item'),
    path('signup/', views.signup, name='signup'),   # new
]
