from django.db import models

class Cliente(models.Model):
    nome = models.CharField(max_length=100)
    email = models.EmailField()
    telefone = models.CharField(max_length=20)
    cep = models.CharField(max_length=8, null=True, blank=True)
    endereco = models.TextField()

    def __str__(self):
        return self.nome
    
    class Meta:
        # Definindo uma permissão personalizada
        permissions = [
            ("clientes_view", "Pode visualizar a lista de clientes"),
        ]
