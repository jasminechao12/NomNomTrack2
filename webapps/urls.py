"""
URL configuration for webapps project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from nomnomtrack import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('oauth/', include('social_django.urls', namespace='social')),
    path('', views.login_action, name='login'),
    path('register/', views.register, name='register'),
    path('register2/', views.register2, name='register2'),

    path("search/", views.food_search, name="food_search"),

    path('home/', views.home, name='home'),
    path("add-food-item", views.add_food_item, name="add_food_item"),
    path('delete-food-item', views.delete_food_item, name="delete_food_item"),
    path("get-food", views.get_food, name='get-food'),

    path('profile<int:user_id>/', views.profile, name='profile'),
    path('get-photo<int:user_id>/', views.get_photo, name="get_photo"),
    path('edit-profile', views.edit_profile, name="edit_profile"),


    path("add-pantry-item", views.add_pantry_item, name="add_pantry_item"),
    path('delete-pantry-item', views.delete_pantry_item, name="delete_pantry_item"),
    path("get-pantry", views.get_pantry, name='get-pantry'),

    path('social/', views.social, name='social'),
    path('follow<int:user_id>/', views.follow, name='follow'),
    path('unfollow<int:user_id>/', views.unfollow, name='unfollow'),
    path('recipe/', views.recipe, name='recipe'),

    path('logout/', views.logout_action, name='logout'),
    path("eat-recipe/", views.eat_recipe, name="eat_recipe"),
]
