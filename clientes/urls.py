from django.urls import path  # Define as rotas HTTP do app clientes.
from clientes import views  # Conecta cada rota à view correspondente.

urlpatterns = [
    path('', views.ClienteListView.as_view(), name='clientes'),
    path('novo/', views.ClienteCreateView.as_view(), name='cliente_create'),
    path('<int:pk>/editar/', views.ClienteUpdateView.as_view(), name='cliente_update'),
    path('<int:pk>/excluir/', views.ClienteDeleteView.as_view(), name='cliente_delete'),
    path('api/cep/<str:cep>/', views.consulta_cep_view, name='consulta_cep'),
]
