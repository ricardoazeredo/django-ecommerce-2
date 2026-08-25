from django import forms  # Fornece ModelForm, widgets e validações do formulário.

from .models import Cliente  # Modelo que será criado ou atualizado pelo formulário.


class ClienteForm(forms.ModelForm):
    cep = forms.CharField(
        required=False,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "inputmode": "numeric",
                "maxlength": "9",
                "placeholder": "00000-000",
                "autocomplete": "postal-code",
            }
        ),
    )

    class Meta:
        model = Cliente
        fields = ["nome", "email", "telefone", "cep", "endereco"]
        widgets = {
            "nome": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "telefone": forms.TextInput(attrs={"class": "form-control"}),
            "endereco": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
        }

    def clean_cep(self):
        cep = self.cleaned_data.get("cep")
        cep_limpo = "".join(filter(str.isdigit, str(cep or "")))

        if not cep_limpo:
            return None

        if len(cep_limpo) != 8:
            raise forms.ValidationError("Informe um CEP válido com 8 dígitos.")

        return cep_limpo
