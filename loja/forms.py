from django import forms
from django.contrib.auth.forms import AuthenticationForm

from categorias.models import Produto

class FormularioLoginCliente(AuthenticationForm):
    username = forms.CharField(
        widget= forms.TextInput(attrs={
            'class': 'input-controle form-control',
            'placeholder': 'E-mail ou Usuário'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class':'input-controle form-control',
            'placeholder': 'Digite sua senha'
        })
    )


class ProdutoForm(forms.ModelForm):  # Passo 1: cria o formulário nativo ligado ao modelo Produto dentro do app loja.
    class Meta:  # Passo 2: configura quais campos do modelo aparecem no formulário.
        model = Produto  # Passo 3: informa que este formulário salva registros da tabela Produto.
        fields = ["imagem", "produto", "descricao", "preco", "categoria"]  # Passo 4: lista os campos editáveis no CRUD.
        widgets = {  # Passo 5: adiciona classes Bootstrap para padronizar a aparência dos campos.
            "imagem": forms.ClearableFileInput(attrs={"class": "form-control"}),  # Passo 6: campo opcional para enviar imagem.
            "produto": forms.TextInput(attrs={"class": "form-control"}),  # Passo 7: campo de texto para o nome do produto.
            "descricao": forms.Textarea(attrs={"class": "form-control", "rows": 4}),  # Passo 8: área de texto para detalhes.
            "preco": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),  # Passo 9: campo decimal para preço.
            "categoria": forms.Select(attrs={"class": "form-select"}),  # Passo 10: seleção da categoria cadastrada.
        }
