from django.urls import path
from clientes import views

urlpatterns = [
    path('', views.ClienteListView.as_view(), name='clientes'),
    path('novo/', views.ClienteCreateView.as_view(), name='cliente_create'),
    path('<int:pk>/editar/', views.ClienteUpdateView.as_view(), name='cliente_update'),
    path('<int:pk>/excluir/', views.ClienteDeleteView.as_view(), name='cliente_delete'),
]
