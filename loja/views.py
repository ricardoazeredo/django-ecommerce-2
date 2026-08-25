# loja/views.py
from decimal import Decimal  # Mantém cálculos monetários do carrinho com precisão decimal.

from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin  # Aplicam login e permissões nas views de classe do CRUD.
from django.shortcuts import render, redirect  # Renderiza templates e redireciona o usuário entre telas.
from django.urls import reverse_lazy  # Resolve URLs por nome em atributos de classes, como success_url.
from django.views.generic import CreateView, DeleteView, ListView, UpdateView  # Fornecem as telas genéricas de listar, criar, editar e excluir produtos.
from django.contrib.auth import login, authenticate, logout  # Controlam autenticação, entrada e saída do usuário.
from django.contrib.auth.decorators import login_required, permission_required  # Protegem views baseadas em função com login e permissões.
from .forms import FormularioLoginCliente, ProdutoForm  # Formulários usados no login e no CRUD de produtos.
from categorias.models import Produto, Categoria  # Produto alimenta loja/carrinho/CRUD; Categoria está importada, mas não é usada diretamente neste arquivo.
from clientes.models import Cliente  # Busca clientes para compor o contexto da página inicial.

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
    categoria_nome = 'tecnologia'
    produtos = Produto.objects.all()
    # O erro acontecia porque Produto.categoria é uma ForeignKey para Categoria,
    # e o modelo Categoria não possui o campo "nome"; o campo correto é "categoria".
    # Por isso o filtro precisa atravessar a ForeignKey e comparar Categoria.categoria.
    produtos_tecnologias = produtos.filter(categoria__categoria__iexact=categoria_nome)
    print(produtos_tecnologias)
    clientes = Cliente.objects.all()
    contexto = {
        'produtos': produtos,
        'tecnologias': produtos_tecnologias,
        'clientes': clientes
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
    return render(request, 'acesso_negado.html')


class ProdutoPermissaoMixin(LoginRequiredMixin, PermissionRequiredMixin):  # Passo 1: centraliza a regra de login e permissão do CRUD no app loja.
    login_url = "login_cliente"  # Passo 2: envia usuários anônimos para a tela de login do projeto.
    raise_exception = False  # Passo 3: permite tratar falta de permissão sem mostrar erro técnico.

    def handle_no_permission(self):  # Passo 4: controla o destino quando o usuário não pode acessar a tela.
        if self.request.user.is_authenticated:  # Passo 5: identifica usuários logados que não têm a permissão exigida.
            return redirect("acesso_negado")  # Passo 6: envia cliente ou outro usuário sem permissão para a página amigável.
        return super().handle_no_permission()  # Passo 7: usuários anônimos continuam indo para o login com parâmetro next.


class ProdutoListView(ProdutoPermissaoMixin, ListView):  # Passo 8: cria a tela nativa de listagem protegida do CRUD.
    model = Produto  # Passo 9: define que a listagem usa o modelo Produto.
    template_name = "loja/produto_list.html"  # Passo 10: define o template usado pela listagem dentro do app loja.
    context_object_name = "produtos"  # Passo 11: define o nome da variável enviada ao template.
    permission_required = "categorias.view_produto"  # Passo 12: exige permissão nativa do modelo Produto.


class ProdutoCreateView(ProdutoPermissaoMixin, CreateView):  # Passo 13: cria a tela nativa de cadastro de produto.
    model = Produto  # Passo 14: define o modelo que será cadastrado.
    form_class = ProdutoForm  # Passo 15: usa o formulário criado em loja/forms.py.
    template_name = "loja/produto_form.html"  # Passo 16: define o template do formulário dentro do app loja.
    permission_required = "categorias.add_produto"  # Passo 17: permite cadastro para atendente, gerente e superusuário.
    success_url = reverse_lazy("produto_list")  # Passo 18: após salvar, volta para a lista de produtos.


class ProdutoUpdateView(ProdutoPermissaoMixin, UpdateView):  # Passo 19: cria a tela nativa de atualização de produto.
    model = Produto  # Passo 20: define o modelo que será atualizado.
    form_class = ProdutoForm  # Passo 21: reaproveita o mesmo formulário do cadastro.
    template_name = "loja/produto_form.html"  # Passo 22: usa o mesmo template para criar e editar.
    permission_required = "categorias.change_produto"  # Passo 23: permite edição apenas para gerente e superusuário.
    success_url = reverse_lazy("produto_list")  # Passo 24: após atualizar, volta para a lista.


class ProdutoDeleteView(ProdutoPermissaoMixin, DeleteView):  # Passo 25: cria a tela nativa de exclusão de produto.
    model = Produto  # Passo 26: define o modelo que será excluído.
    template_name = "loja/produto_confirm_delete.html"  # Passo 27: define o template de confirmação dentro do app loja.
    permission_required = "categorias.delete_produto"  # Passo 28: permite exclusão apenas para gerente e superusuário.
    success_url = reverse_lazy("produto_list")  # Passo 29: após excluir, volta para a lista.


def montar_contexto_carrinho(request):
    carrinho = request.session.get('carrinho', {})
    produtos_carrinho = []
    total = 0

    for produto_id, item in carrinho.items():
        produto = Produto.objects.get(id=produto_id)
        quantidade = item['quantidade']
        preco = Decimal(item['preco'])
        subtotal = quantidade * preco
        total += subtotal

        produtos_carrinho.append({
            'produto': produto,
            'quantidade': quantidade,
            'preco': preco,
            'subtotal': subtotal
        })

    return {
        'produtos_carrinho': produtos_carrinho,
        'total': total
    }


def detalhe_carrinho(request):
    contexto = montar_contexto_carrinho(request)
    return render(request, 'loja/detalhe_carrinho.html', contexto)


def checkout(request):
    contexto = montar_contexto_carrinho(request)
    return render(request, 'loja/checkout.html', contexto)


def checkout_complete(request):
    # Processamento do pagamento ou criação de registro...
    
    # Remove as chaves de compra da sessão
    if 'carrinho' in request.session:
        del request.session['carrinho']
    
    if 'carrinho_items_count' in request.session:
        del request.session['carrinho_items_count']
        
    if 'guest_info' in request.session:
        del request.session['guest_info']

    request.session.modified = True
    return render(request, 'loja/checkout_success.html')
