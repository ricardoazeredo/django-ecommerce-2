# loja/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required, permission_required
from .forms import FormularioLoginCliente
from categorias.models import Produto, Categoria
from clientes.models import Cliente

def login_cliente(request):
    # Se o usuário já estiver logado, redireciona para a home
    if request.user.is_authenticated:
        return redirect('home_produtos')

    if request.method == 'POST':
        form = FormularioLoginCliente(request, data=request.POST)
        if form.is_valid():
            # Coleta os dados limpos e validados
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            usuario = authenticate(username=username, password=password)
            
            if usuario is not None:
                login(request, usuario)
                # Se o usuário tentou acessar uma página protegida antes do login,
                # o Django salva essa URL no parâmetro 'next'
                redirect_to = request.GET.get('next', 'home_produtos')
                return redirect(redirect_to)
    else:
        form = FormularioLoginCliente()
        
    return render(request, 'loja/login.html', {'form': form})

def logout_cliente(request):
    logout(request)
    return redirect('home_produtos')

# Página simples de produtos (Acesso Público)
def home_produtos(request):
    produtos = Produto.objects.all()
    produtos_tecnologias = Categoria.objects.all()
    clientes = Cliente.objects.all()
    contexto = {
        'produtos': produtos, 
        'tecnologias': produtos_tecnologias,
        'clientes':  clientes   
    }

    return render(request, 'loja/home.html', contexto)

# View Restrita: Exige login E a permissão de visualizar relatórios de vendas
# Se não estiver logado -> vai para a tela de login
# Se estiver logado mas sem a permissão -> vai para o redirect_field_name (ou gera HTTP 403)
@login_required(login_url='login_cliente')
@permission_required('loja.view_relatorio_vendas', login_url='acesso_negado', raise_exception=False)
def painel_financeiro(request):
    return render(request, 'loja/painel-financeiro.html')

def acesso_negado(request):
    return render(request, 'loja/acesso_negado.html')
