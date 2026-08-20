from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand

from categorias.models import Produto
from clientes.models import Cliente
from loja.models import RelatorioVendas


class Command(BaseCommand):
    help = "Cria/atualiza grupos e permissões de cliente, atendente e gerente."

    def handle(self, *args, **options):
        produto_content_type = ContentType.objects.get_for_model(Produto)
        cliente_content_type = ContentType.objects.get_for_model(Cliente)
        relatorio_content_type = ContentType.objects.get_for_model(RelatorioVendas)

        permissoes_produto = self._get_or_create_permissions(
            produto_content_type,
            {
                "add_produto": "Can add produto",
                "change_produto": "Can change produto",
                "delete_produto": "Can delete produto",
                "view_produto": "Can view produto",
            },
        )
        permissoes_cliente = self._get_or_create_permissions(
            cliente_content_type,
            {
                "add_cliente": "Can add cliente",
                "change_cliente": "Can change cliente",
                "delete_cliente": "Can delete cliente",
                "view_cliente": "Can view cliente",
            },
        )
        permissao_relatorio = self._get_or_create_permission(
            relatorio_content_type,
            "view_relatorio_vendas",
            "Pode visualizar o faturamento e relatórios financeiros",
        )

        cliente, _ = Group.objects.get_or_create(name="cliente")
        atendente, _ = Group.objects.get_or_create(name="atendente")
        gerente, _ = Group.objects.get_or_create(name="gerente")

        todas_permissoes_produto = list(permissoes_produto.values())
        todas_permissoes_cliente = list(permissoes_cliente.values())

        cliente.permissions.remove(
            *todas_permissoes_produto,
            *todas_permissoes_cliente,
            permissao_relatorio,
        )

        atendente.permissions.add(
            permissoes_produto["add_produto"],
            permissoes_produto["view_produto"],
            permissoes_cliente["add_cliente"],
            permissoes_cliente["view_cliente"],
        )
        atendente.permissions.remove(
            permissoes_produto["change_produto"],
            permissoes_produto["delete_produto"],
            permissoes_cliente["change_cliente"],
            permissoes_cliente["delete_cliente"],
            permissao_relatorio,
        )

        gerente.permissions.add(
            *todas_permissoes_produto,
            *todas_permissoes_cliente,
            permissao_relatorio,
        )

        self.stdout.write(
            self.style.SUCCESS("Grupos e permissões criados/atualizados com sucesso.")
        )

    def _get_or_create_permissions(self, content_type, permissions):
        return {
            codename: self._get_or_create_permission(content_type, codename, name)
            for codename, name in permissions.items()
        }

    def _get_or_create_permission(self, content_type, codename, name):
        permission, created = Permission.objects.get_or_create(
            content_type=content_type,
            codename=codename,
            defaults={"name": name},
        )

        if not created and permission.name != name:
            permission.name = name
            permission.save(update_fields=["name"])

        return permission
