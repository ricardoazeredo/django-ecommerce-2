from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, permission_required
from .models import Cliente
from loja.views import acesso_negado

@login_required(login_url='login_cliente')
@permission_required('cliente.clientes_view',login_url='acesso_negado', raise_exception=False)
def clientes_view(request):
    clientes = Cliente.objects.all()
    return render(request, 'clientes/index.html', {'clientes': clientes})