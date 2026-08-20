from django.contrib.auth.models import Permission, User
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from django.urls import reverse

from .models import Cliente


class ClienteCrudTests(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user(
            username="atendente",
            password="senha-segura",
        )
        content_type = ContentType.objects.get_for_model(Cliente)
        permissoes = Permission.objects.filter(
            content_type=content_type,
            codename__in=[
                "add_cliente",
                "change_cliente",
                "delete_cliente",
                "view_cliente",
            ],
        )
        self.usuario.user_permissions.add(*permissoes)
        self.client.login(username="atendente", password="senha-segura")

    def test_lista_clientes_exibe_botao_de_cadastro(self):
        response = self.client.get(reverse("clientes"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Cadastrar cliente")

    def test_cadastra_cliente(self):
        response = self.client.post(
            reverse("cliente_create"),
            {
                "nome": "Maria Silva",
                "email": "maria@example.com",
                "telefone": "11999990000",
                "cep": "12345678",
                "endereco": "Rua Central, 100",
            },
        )

        self.assertRedirects(response, reverse("clientes"))
        self.assertTrue(Cliente.objects.filter(email="maria@example.com").exists())

    def test_edita_cliente(self):
        cliente = Cliente.objects.create(
            nome="Maria Silva",
            email="maria@example.com",
            telefone="11999990000",
            cep=12345678,
            endereco="Rua Central, 100",
        )

        response = self.client.post(
            reverse("cliente_update", args=[cliente.pk]),
            {
                "nome": "Maria Souza",
                "email": "maria@example.com",
                "telefone": "11888880000",
                "cep": "12345678",
                "endereco": "Rua Central, 200",
            },
        )

        self.assertRedirects(response, reverse("clientes"))
        cliente.refresh_from_db()
        self.assertEqual(cliente.nome, "Maria Souza")
        self.assertEqual(cliente.telefone, "11888880000")

    def test_exclui_cliente(self):
        cliente = Cliente.objects.create(
            nome="Maria Silva",
            email="maria@example.com",
            telefone="11999990000",
            cep=12345678,
            endereco="Rua Central, 100",
        )

        response = self.client.post(reverse("cliente_delete", args=[cliente.pk]))

        self.assertRedirects(response, reverse("clientes"))
        self.assertFalse(Cliente.objects.filter(pk=cliente.pk).exists())
