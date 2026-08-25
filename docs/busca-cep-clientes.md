# Busca automática de CEP no cadastro de clientes

## Objetivo

Ao digitar um CEP válido no formulário de cadastro ou edição de clientes, o sistema consulta uma rota Python interna e preenche o campo de endereço automaticamente.

## Fluxo implementado

1. O usuário digita o CEP no campo `cep`.
2. O JavaScript mantém apenas números, aplica a máscara `00000-000` e espera o CEP chegar a 8 dígitos.
3. Quando o CEP tem 8 dígitos, o JavaScript chama a rota:

```text
/clientes/api/cep/<cep>/
```

4. A view `consulta_cep_view` consulta primeiro o cache do Django.
5. Se o CEP não estiver em cache, o serviço `BrasilAPIService` consulta a BrasilAPI e, se necessário, tenta o ViaCEP como fallback usando `urllib`, biblioteca padrão do Python.
6. A view monta o campo `endereco` com rua, bairro, cidade e UF.
7. A resposta JSON retorna para o navegador.
8. O JavaScript copia `dados.endereco` para o campo `endereco` do formulário.

## Arquivos alterados

- `clientes/forms.py`: o campo `cep` passou a usar entrada textual com máscara no navegador e validação de 8 dígitos no servidor.
- `clientes/templates/clientes/cliente_form.html`: o formulário recebeu `data-cep-url-template` e uma área de feedback abaixo do CEP.
- `static/js/scripts.js`: foi adicionada a lógica de máscara, debounce, chamada `fetch` e preenchimento automático do endereço.
- `clientes/views.py`: já contém a rota Python `consulta_cep_view`, responsável por retornar os dados do CEP em JSON.
- `clientes/services.py`: consulta a BrasilAPI com `urllib`, evitando dependência externa como `requests`.
- `clientes/urls.py`: já contém a rota `api/cep/<str:cep>/`.

## Tratamento de erros

- CEP com menos ou mais de 8 dígitos: retorna HTTP `400`.
- CEP com 8 dígitos, mas inexistente nas APIs consultadas: retorna HTTP `404`.
- Falha de rede, DNS, timeout ou indisponibilidade das APIs externas: retorna HTTP `503`.

Essa separação evita mostrar "CEP não encontrado" quando o problema real é indisponibilidade do serviço externo.

## Observação técnica

O modelo armazena `cep` como `CharField(max_length=8)`. Isso é necessário porque CEP não deve ser tratado como número: CEPs iniciados por zero, como `01001-000`, precisam preservar todos os 8 dígitos.
