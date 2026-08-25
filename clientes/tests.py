from unittest.mock import patch

from django.contrib.auth.models import Permission, User
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from django.urls import reverse

from .models import Cliente
from .services import CepServiceError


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
                "cep": "12345-678",
                "endereco": "Rua Central, 100",
            },
        )

        self.assertRedirects(response, reverse("clientes"))
        self.assertTrue(Cliente.objects.filter(email="maria@example.com").exists())
        self.assertEqual(Cliente.objects.get(email="maria@example.com").cep, "12345678")

    def test_cadastra_cliente_com_cep_iniciado_por_zero(self):
        response = self.client.post(
            reverse("cliente_create"),
            {
                "nome": "Joao Silva",
                "email": "joao@example.com",
                "telefone": "11999990000",
                "cep": "01001-000",
                "endereco": "Praca da Se",
            },
        )

        self.assertRedirects(response, reverse("clientes"))
        self.assertEqual(Cliente.objects.get(email="joao@example.com").cep, "01001000")

    def test_edita_cliente(self):
        cliente = Cliente.objects.create(
            nome="Maria Silva",
            email="maria@example.com",
            telefone="11999990000",
            cep="12345678",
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
            cep="12345678",
            endereco="Rua Central, 100",
        )

        response = self.client.post(reverse("cliente_delete", args=[cliente.pk]))

        self.assertRedirects(response, reverse("clientes"))
        self.assertFalse(Cliente.objects.filter(pk=cliente.pk).exists())

    @patch("clientes.views.BrasilAPIService.buscar_cep")
    def test_consulta_cep_retorna_json(self, buscar_cep):
        buscar_cep.return_value = {
            "cep": "12345678",
            "state": "SP",
            "city": "Sao Paulo",
            "neighborhood": "Centro",
            "street": "Rua Central",
            "service": "brasilapi",
        }

        response = self.client.get(reverse("consulta_cep", args=["12345678"]))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["street"], "Rua Central")
        self.assertEqual(response.json()["endereco"], "Rua Central, Centro, Sao Paulo - SP")

    @patch("clientes.views.BrasilAPIService.buscar_cep")
    def test_consulta_cep_servico_indisponivel_retorna_503(self, buscar_cep):
        buscar_cep.side_effect = CepServiceError()

        response = self.client.get(reverse("consulta_cep", args=["01001000"]))

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["erro"], "Serviço de CEP indisponível. Tente novamente em instantes.")

    def test_consulta_cep_com_tamanho_invalido_retorna_400(self):
        response = self.client.get(reverse("consulta_cep", args=["123"]))

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["erro"], "Informe um CEP com 8 dígitos.")
