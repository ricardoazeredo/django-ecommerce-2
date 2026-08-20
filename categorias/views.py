from django.shortcuts import get_object_or_404, render, redirect

from .models import Categoria, Produto


def home(request):
    categorias = Categoria.objects.all()
    produtos = Produto.objects.all()
    return render(request, "categoria/index.html", {"categorias": categorias, "produtos": produtos})


def listar_categorias(request):
    categoria = Categoria.objects.all()
    return render(request, "categoria/lista_categoria.html", {"categoria": categoria})

def cart_add(request, produto_id):
    produto = get_object_or_404(Produto, id=produto_id)
    # Obtém o carrinho atual ou inicializa um vazio
    carrinho = request.session.get('carrinho', {})
    str_id = str(produto_id)

    if str_id in carrinho:
        carrinho[str_id]['quantidade'] += 1
    else:
        carrinho[str_id] = {
            'quantidade': 1,
            'preco': str(produto.preco)
        }

    # Atualiza o carrinho e o contador de itens no cabeçalho
    request.session['carrinho'] = carrinho
    request.session['carrinho_items_count'] = sum(item['quantidade'] for item in carrinho.values())
    request.session.modified = True

    return redirect('detalhe_carrinho')

def remover_carrinho(request, produto_id):
    carrinho = request.session.get('carrinho', {})
    str_id = str(produto_id)

    if str_id in carrinho:
        del carrinho[str_id]
        request.session['carrinho'] = carrinho
        request.session['carrinho_items_count'] = sum(item['quantidade'] for item in carrinho.values())
        request.session.modified = True

    return redirect('detalhe_carrinho')