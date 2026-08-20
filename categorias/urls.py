"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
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

from django.urls import path  # Passo 1: importa o helper nativo para declarar rotas.

from categorias import views  # Passo 2: importa as views do app categorias.


urlpatterns = [  # Passo 3: lista todas as URLs do app categorias.
    path("", views.home, name="categorias"),  # Passo 4: mantém a listagem pública de categorias.
    path("carrinho/adicionar/<int:produto_id>/", views.cart_add, name="cart_add"),
    path("carrinho/remover/<int:produto_id>/", views.remover_carrinho, name="remover_carrinho"),
]
