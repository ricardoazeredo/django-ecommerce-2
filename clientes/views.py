from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin  # Exigem login e permissões nas views baseadas em classe.
from django.shortcuts import redirect  # Redireciona usuários sem permissão para a tela adequada.
from django.urls import reverse_lazy  # Resolve nomes de rotas depois que o Django termina de carregar as URLs.
from django.views.generic import CreateView, DeleteView, ListView, UpdateView  # Fornecem o CRUD genérico de clientes.
from django.http import JsonResponse  # Retorna respostas JSON para a consulta de CEP via JavaScript.
from django.core.cache import cache  # Guarda consultas de CEP temporariamente para evitar chamadas repetidas às APIs externas.
from django.views.decorators.http import require_GET  # Restringe a rota de CEP para aceitar somente requisições GET.

from .services import BrasilAPIService, CepServiceError  # Consulta APIs de CEP e sinaliza falhas de serviço externo.
from .forms import ClienteForm  # Define os campos e validações usados no cadastro/edição de clientes.
from .models import Cliente  # Modelo usado nas listagens, criação, edição e exclusão.


class ClientePermissaoMixin(LoginRequiredMixin, PermissionRequiredMixin):
    login_url = "login_cliente"
    raise_exception = False

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            return redirect("acesso_negado")
        return super().handle_no_permission()


class ClienteListView(ClientePermissaoMixin, ListView):
    model = Cliente
    template_name = "clientes/index.html"
    context_object_name = "clientes"
    permission_required = "clientes.view_cliente"


class ClienteCreateView(ClientePermissaoMixin, CreateView):
    model = Cliente
    form_class = ClienteForm
    template_name = "clientes/cliente_form.html"
    permission_required = "clientes.add_cliente"
    success_url = reverse_lazy("clientes")


class ClienteUpdateView(ClientePermissaoMixin, UpdateView):
    model = Cliente
    form_class = ClienteForm
    template_name = "clientes/cliente_form.html"
    permission_required = "clientes.change_cliente"
    success_url = reverse_lazy("clientes")


class ClienteDeleteView(ClientePermissaoMixin, DeleteView):
    model = Cliente
    template_name = "clientes/cliente_confirm_delete.html"
    permission_required = "clientes.delete_cliente"
    success_url = reverse_lazy("clientes")


def montar_endereco_cep(dados):
    rua = dados.get("street") or dados.get("logradouro")
    bairro = dados.get("neighborhood") or dados.get("bairro")
    cidade = dados.get("city") or dados.get("localidade")
    estado = dados.get("state") or dados.get("uf")
    cidade_estado = f"{cidade} - {estado}" if cidade and estado else cidade or estado

    return ", ".join(parte for parte in [rua, bairro, cidade_estado] if parte)


@require_GET
def consulta_cep_view(request, cep: str):
    cep_limpo = "".join(filter(str.isdigit, str(cep)))

    if len(cep_limpo) != 8:
        return JsonResponse({"erro": "Informe um CEP com 8 dígitos."}, status=400)

    cache_key = f"cep_data_{cep_limpo}"
    
    # 1. Tenta recuperar do cache do Django (Redis/Memcached/LocMem)
    dados = cache.get(cache_key)
    
    if not dados:
        # 2. Se não estiver em cache, consulta a API externa
        try:
            dados = BrasilAPIService.buscar_cep(cep_limpo)
        except CepServiceError:
            return JsonResponse(
                {"erro": "Serviço de CEP indisponível. Tente novamente em instantes."},
                status=503,
            )
        
        if not dados:
            return JsonResponse({"erro": "CEP não encontrado."}, status=404)
        
        # 3. Salva no cache por 24 horas (86400 segundos)
        cache.set(cache_key, dados, timeout=86400)

    dados = {**dados, "endereco": montar_endereco_cep(dados)}
    return JsonResponse(dados)
