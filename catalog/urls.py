from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('home/', views.home, name='home'),
    path('song/<int:song_id>/like/', views.toggle_like, name='toggle_like'),
    path('artist/<int:artist_id>/follow/', views.toggle_follow, name='toggle_follow'),
    path('dashboard/', views.artist_dashboard, name='artist_dashboard'),
    path('admin-panel/', views.superuser_dashboard, name='superuser_dashboard'),
    path('song/add/', views.SongCreateView.as_view(), name='song_add'),
    path('song/<int:song_id>/edit/', views.song_edit, name='song_edit'),
    path('song/<int:song_id>/delete/', views.song_delete, name='song_delete'),
    path('artist/<int:artist_id>/delete/', views.artist_delete, name='artist_delete'),
]