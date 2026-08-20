from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .forms import ClienteForm
from .models import Cliente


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
