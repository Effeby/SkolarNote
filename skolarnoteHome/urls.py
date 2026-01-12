"""
URL configuration for PrjSkolarNote project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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

from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('ajouter-cours/', views.add_cours_view, name='add_cours'),
    path('mes-cours/', views.mes_cours_view, name='mes_cours'),
    path('cours/<int:course_id>/', views.detail_cours_view, name='detail_cours'),
    path('cours/<int:course_id>/chapter/<int:chapter_id>/toggle/', views.toggle_chapter_completion, name='toggle_chapter'),
    path('cours/<int:course_id>/attendance/mark/', views.mark_attendance, name='mark_attendance'),
    path('cours/<int:course_id>/session/finish/', views.finish_session, name='finish_session'),
    path('cours/<int:course_id>/finish/', views.finish_course_view, name='finish_course'),
    path('programmer-devoir/', views.progDevoir_view, name='prog_devoir'),
    path('emploi-temps/', views.emploi_temps_view, name='emploi_temps'),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
