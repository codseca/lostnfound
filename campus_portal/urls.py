# from django.contrib import admin
# from django.urls import path
# from lostfound import views
# from django.conf import settings
# from django.conf.urls.static import static

# # urlpatterns = [
# #     path('admin/', admin.site.urls),
# #     path('', views.item_list, name='item_list'),
# #     path('add/', views.add_item, name='add_item'),
# #     path('verify/', views.verify_items, name='verify_items'),
# # ]


# urlpatterns = [
#     path('', views.item_list, name='item_list'),
#     path('add/', views.add_item, name='add_item'),
#     path('delete/<int:item_id>/', views.delete_item, name='delete_item'),
# ]
# if settings.DEBUG:
#     urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)from django.contrib import admin
# from django.contrib import admin
# from django.urls import path, include
# from django.conf import settings
# from django.conf.urls.static import static


# urlpatterns = [
#     path('admin/', admin.site.urls),  # <-- this enables the admin panel
#     path('', include('lostfound.urls')),  # your lostfound app URLs
# ]

# # Serve media files in development
# if settings.DEBUG:
#     urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
# from django.contrib import admin
# from django.urls import path, include
# from django.conf import settings
# from django.conf.urls.static import static

# urlpatterns = [
#     path('admin/', admin.site.urls),
#     path('', include('lostfound.urls')),  # app routes
#     path('accounts/', include('django.contrib.auth.urls')),  # login/logout
# ]

# if settings.DEBUG:
#     urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from lostfound import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    # Lost & Found app
    path('', views.dashboard, name='dashboard'),
    path('items/', views.item_list, name='item_list'),
    path('add/', views.add_item, name='add_item'),
    path('item/<int:item_id>/', views.item_detail, name='item_detail'),
    path('item/<int:item_id>/claim/', views.claim_item, name='claim_item'),
    path('item/<int:item_id>/contact/', views.contact_owner, name='contact_owner'),
    path('delete/<int:item_id>/', views.delete_item, name='delete_item'),

    # Student entry and dashboard (session-based)
    path('student-entry/', views.student_entry, name='student_entry'),
    path('student-dashboard/', views.student_dashboard, name='student_dashboard'),
    path('student/add/', views.student_add_item, name='student_add_item'),
    path('student/item/<int:item_id>/', views.student_item_detail, name='student_item_detail'),
    path('student/logout/', views.student_logout, name='student_logout'),

    # Students app (no DB) - moved to avoid conflicts
    path('students/', include('students.urls')),

    # Admin functions
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/verify/<int:item_id>/', views.admin_verify_item, name='admin_verify_item'),
    path('admin/update-status/<int:item_id>/', views.admin_update_status, name='admin_update_status'),

    # Auth
    path('signup/', views.signup, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html', next_page='dashboard'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='dashboard'), name='logout'),
]

# serve media files (photos)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
