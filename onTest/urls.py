"""onTest URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.1/topics/http/urls/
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
from django.conf import settings
from django.contrib import admin
from django.urls import path, re_path
from django.views.static import serve

from app import views
from app.views import announcement_detail


urlpatterns = [
    path('admin/', admin.site.urls),
    path('index/', views.index, name='index'),
    re_path(r'media/(?P<path>.*)$',serve,{'document_root':settings.MEDIA_ROOT}),
    path('login/', views.login_, name='login'),
    path('', views.login_, name='login'),
    path('logout/', views.logout, name='logout'),
    path('register/', views.register, name='register'),

    path('problem/detail/<int:problem_id>', views.problem_detail, name='problem_detail'),

    path('submit/code/', views.submit_code, name='submit_code'),
    path('announcement/<int:pk>/', announcement_detail, name='announcement-detail'),

    path('blogs/', views.blog_list, name='blog_list'),
    path('blogs/<int:blog_id>/', views.blog_detail, name='blog_detail'),  # 博客详情

    path('exams/', views.exam_list, name='exam_list'),  # 考试列表页面
    path('exams/<int:exam_id>/', views.exam_detail, name='exam_detail'),  # 考试详情页面

    path('submit_exam/', views.submit_exam, name='submit_exam'),

    path('points/list/', views.point_list, name='point_list'),
    path('points/<int:blog_id>/', views.point_detail, name='point_detail'),  # 基础详情

    path('scores/<int:examid>', views.score_view, name='score_view'),

    path('edit_user/', views.edit_user, name='edit_user'),
]

