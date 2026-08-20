def carrinho_items_count(request):
    carrinho = request.session.get("carrinho", {})
    total_itens = 0

    for item in carrinho.values():
        total_itens += int(item.get("quantity", item.get("quantidade", 0)))

    return {
        "carrinho_items_count": total_itens,
    }
