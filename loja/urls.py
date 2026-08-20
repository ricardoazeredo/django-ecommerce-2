# loja/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_produtos, name='home_produtos'),
    path('entrar/', views.login_cliente, name='login_cliente'),
    path('sair/', views.logout_cliente, name='logout_cliente'),
    path('painel-vendas/', views.painel_financeiro, name='painel_financeiro'),
    path('restrito/', views.acesso_negado, name='acesso_negado'),
    path('produtos/', views.ProdutoListView.as_view(), name='produto_list'),
    path('produtos/novo/', views.ProdutoCreateView.as_view(), name='produto_create'),
    path('produtos/<int:pk>/editar/', views.ProdutoUpdateView.as_view(), name='produto_update'),
    path('produtos/<int:pk>/excluir/', views.ProdutoDeleteView.as_view(), name='produto_delete'),
    path('carrinho/', views.detalhe_carrinho, name='detalhe_carrinho'),
    path('checkout/', views.checkout, name='checkout'),
    path('checkout/complete/', views.checkout_complete, name='checkout_complete'),
]
