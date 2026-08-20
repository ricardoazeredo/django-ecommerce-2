# Sessions no carrinho de compras e checkout

Este documento explica o fluxo de `session` usado no carrinho de compras do projeto.

No Django, a `session` permite guardar dados temporários por usuário no navegador. Neste projeto, ela é usada para manter os produtos adicionados ao carrinho enquanto o usuário navega pelas páginas.

## 1. Estrutura do carrinho na sessão

O carrinho fica salvo em:

```python
request.session["carrinho"]
```

Cada produto é salvo usando o ID do produto como chave:

```python
{
    "1": {
        "quantidade": 2,
        "preco": "199.90"
    },
    "3": {
        "quantidade": 1,
        "preco": "89.90"
    }
}
```

Neste exemplo:

- O produto de ID `1` foi adicionado 2 vezes.
- O produto de ID `3` foi adicionado 1 vez.
- O preço é salvo como texto para evitar problema de serialização com `Decimal`.

## 2. Adicionando produto ao carrinho

A view responsável por adicionar um produto está em `categorias/views.py`:

```python
def cart_add(request, produto_id):
    produto = get_object_or_404(Produto, id=produto_id)
    carrinho = request.session.get('carrinho', {})
    str_id = str(produto_id)

    if str_id in carrinho:
        carrinho[str_id]['quantidade'] += 1
    else:
        carrinho[str_id] = {
            'quantidade': 1,
            'preco': str(produto.preco)
        }

    request.session['carrinho'] = carrinho
    request.session['carrinho_items_count'] = sum(item['quantidade'] for item in carrinho.values())
    request.session.modified = True

    return redirect('detalhe_carrinho')
```

Passo a passo:

1. A view recebe o `produto_id` pela URL.
2. Busca o produto no banco com `get_object_or_404`.
3. Recupera o carrinho atual da sessão. Se não existir, cria um dicionário vazio.
4. Converte o ID para string, porque chaves de sessão são serializadas melhor como texto.
5. Se o produto já existir no carrinho, aumenta a quantidade.
6. Se ainda não existir, adiciona o produto com quantidade `1` e preço.
7. Salva o carrinho atualizado em `request.session["carrinho"]`.
8. Atualiza o contador `request.session["carrinho_items_count"]`.
9. Marca a sessão como modificada com `request.session.modified = True`.
10. Redireciona para a página de detalhe do carrinho.

## 3. URL para adicionar produto

A rota fica em `categorias/urls.py`:

```python
path("carrinho/adicionar/<int:produto_id>/", views.cart_add, name="cart_add")
```

Como o app `categorias` está incluído em `/categorias/`, a URL final fica:

```text
/categorias/carrinho/adicionar/1/
```

O número `1` representa o ID do produto.

## 4. Botão para adicionar produto

Na página de produtos, o botão usa a URL `cart_add`:

```django
<a class="btn btn-sm btn-success" href="{% url 'cart_add' produto.id %}">
    Adicionar ao carrinho
</a>
```

Esse botão fica dentro da linha de cada produto na tabela. Assim, cada botão envia o ID correto do produto clicado.

## 5. Contador global com Context Processor

Para mostrar o total de itens em todas as páginas, foi criado um context processor em `core/context_processors.py`:

```python
def carrinho_items_count(request):
    carrinho = request.session.get("carrinho", {})
    total_itens = 0

    for item in carrinho.values():
        total_itens += int(item.get("quantity", item.get("quantidade", 0)))

    return {
        "carrinho_items_count": total_itens,
    }
```

Ele faz o seguinte:

1. Lê o carrinho da sessão.
2. Soma a quantidade de todos os produtos.
3. Retorna a variável `carrinho_items_count`.

Essa variável fica disponível automaticamente em qualquer template.

## 6. Registrando o Context Processor

O context processor foi registrado em `core/settings.py`, dentro de `TEMPLATES`:

```python
'core.context_processors.carrinho_items_count',
```

Exemplo:

```python
'context_processors': [
    'django.template.context_processors.request',
    'django.contrib.auth.context_processors.auth',
    'django.contrib.messages.context_processors.messages',
    'core.context_processors.carrinho_items_count',
]
```

Depois disso, qualquer template pode usar:

```django
{{ carrinho_items_count }}
```

## 7. Mostrando o contador no navbar

No arquivo `templates/components/_navbar.html`, o contador aparece no link do carrinho:

```django
<li>
    <a href="{% url 'detalhe_carrinho' %}">
        Carrinho ({{ carrinho_items_count|default:0 }})
    </a>
</li>
```

O filtro `default:0` garante que apareça `0` caso a variável não tenha valor.

## 8. Página de detalhe do carrinho

A view `detalhe_carrinho` fica em `loja/views.py`.

Ela usa a função auxiliar `montar_contexto_carrinho`:

```python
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
```

Essa função:

1. Lê o carrinho da sessão.
2. Percorre os produtos salvos.
3. Busca cada produto no banco.
4. Calcula subtotal de cada item.
5. Calcula o total geral.
6. Monta uma lista chamada `produtos_carrinho`.
7. Retorna os dados para o template.

A view renderiza o template:

```python
def detalhe_carrinho(request):
    contexto = montar_contexto_carrinho(request)
    return render(request, 'loja/detalhe_carrinho.html', contexto)
```

## 9. Removendo produto do carrinho

A view de remoção está em `categorias/views.py`:

```python
def remover_carrinho(request, produto_id):
    carrinho = request.session.get('carrinho', {})
    str_id = str(produto_id)

    if str_id in carrinho:
        del carrinho[str_id]
        request.session['carrinho'] = carrinho
        request.session['carrinho_items_count'] = sum(item['quantidade'] for item in carrinho.values())
        request.session.modified = True

    return redirect('detalhe_carrinho')
```

Passo a passo:

1. Recebe o ID do produto pela URL.
2. Recupera o carrinho da sessão.
3. Converte o ID para string.
4. Verifica se o produto está no carrinho.
5. Remove o item com `del carrinho[str_id]`.
6. Salva o carrinho atualizado na sessão.
7. Atualiza o contador.
8. Redireciona para o detalhe do carrinho.

## 10. URL para remover produto

A rota fica em `categorias/urls.py`:

```python
path("carrinho/remover/<int:produto_id>/", views.remover_carrinho, name="remover_carrinho")
```

A URL final fica:

```text
/categorias/carrinho/remover/1/
```

## 11. Botão para remover produto

No template `loja/templates/loja/detalhe_carrinho.html`, o botão fica na linha de cada produto:

```django
<a class="btn btn-sm btn-danger" href="{% url 'remover_carrinho' item.produto.id %}">
    Remover
</a>
```

Cada botão remove apenas o produto da sua própria linha.

## 12. Botão para ir ao checkout

Na página do carrinho, quando existem produtos, aparece o botão:

```django
<a class="btn btn-primary" href="{% url 'checkout' %}">
    Ir para checkout
</a>
```

Esse botão envia o usuário para a rota:

```text
/checkout/
```

## 13. Página de checkout

A view `checkout` também usa `montar_contexto_carrinho`:

```python
def checkout(request):
    contexto = montar_contexto_carrinho(request)
    return render(request, 'loja/checkout.html', contexto)
```

Assim, a página de checkout mostra os mesmos produtos, quantidades, subtotais e total do carrinho.

A rota fica em `loja/urls.py`:

```python
path('checkout/', views.checkout, name='checkout')
```

## 14. Botão para finalizar compra

No template `loja/templates/loja/checkout.html`, existe o botão:

```django
<a class="btn btn-success" href="{% url 'checkout_complete' %}">
    Finalizar compra
</a>
```

Esse botão envia o usuário para:

```text
/checkout/complete/
```

## 15. Finalizando o checkout

A view `checkout_complete` fica em `loja/views.py`:

```python
def checkout_complete(request):
    if 'carrinho' in request.session:
        del request.session['carrinho']

    if 'carrinho_items_count' in request.session:
        del request.session['carrinho_items_count']

    if 'guest_info' in request.session:
        del request.session['guest_info']

    request.session.modified = True
    return render(request, 'loja/checkout_success.html')
```

Passo a passo:

1. Remove `request.session["carrinho"]`.
2. Remove `request.session["carrinho_items_count"]`.
3. Remove `request.session["guest_info"]`, caso exista.
4. Marca a sessão como modificada.
5. Renderiza a página de sucesso.

Depois disso, o carrinho fica vazio e o contador global volta para `0`.

## 16. Fluxo completo

O fluxo final é:

1. Usuário vê a lista de produtos.
2. Clica em `Adicionar ao carrinho`.
3. O produto é salvo em `request.session["carrinho"]`.
4. O contador global é atualizado automaticamente pelo context processor.
5. Usuário acessa o carrinho pelo navbar.
6. No carrinho, pode remover produtos individualmente.
7. Clica em `Ir para checkout`.
8. Confere os produtos na página de checkout.
9. Clica em `Finalizar compra`.
10. A sessão do carrinho é limpa.
11. A página de sucesso é exibida.

## 17. Arquivos envolvidos

- `categorias/views.py`: adiciona e remove produtos da sessão.
- `categorias/urls.py`: registra as URLs de adicionar e remover.
- `core/context_processors.py`: calcula o contador global do carrinho.
- `core/settings.py`: registra o context processor.
- `templates/components/_navbar.html`: mostra o contador global.
- `loja/views.py`: monta o detalhe do carrinho, checkout e finalização.
- `loja/urls.py`: registra carrinho, checkout e checkout complete.
- `loja/templates/loja/home.html`: mostra o botão de adicionar produto.
- `loja/templates/loja/detalhe_carrinho.html`: mostra o carrinho e botão de remover.
- `loja/templates/loja/checkout.html`: mostra o resumo do checkout e botão de finalizar.
- `loja/templates/loja/checkout_success.html`: mostra a página de compra finalizada.
