from django.db import models

class RelatorioVendas(models.Model):
    # Modelo para fins de registro no banco de dados
    data_criacao = models.DateTimeField(auto_now_add=True)
    faturamento_total = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        # Definindo uma permissão personalizada
        permissions = [
            ("view_relatorio_vendas", "Pode visualizar o faturamento e relatórios financeiros"),
        ]

