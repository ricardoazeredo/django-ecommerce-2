# Django Ecommerce 2

Projeto Django com loja, categorias, clientes, login e CRUD nativo de produtos e clientes com permissões por grupos.

## 1. Instalar dependências

```bash
pip install -r requirements.txt
```

## 2. Aplicar migrations

```bash
python3 manage.py migrate
```

Esse comando cria as tabelas do Django, aplica o modelo `Produto` e executa a migration `loja.0002_cria_grupos_permissoes_produto`.

## 3. Estrutura de usuários

O projeto mantém o superusuário padrão do Django.

```bash
python3 manage.py createsuperuser
```

Depois de aplicar as migrations, estes grupos são criados automaticamente:

- `cliente`: não possui permissão para o CRUD administrativo de produtos.
- `atendente`: pode acessar as listas administrativas e cadastrar produtos e clientes.
- `gerente`: pode cadastrar, atualizar e excluir produtos e clientes.

O superusuário não precisa entrar nesses grupos, porque `is_superuser=True` já recebe todas as permissões pelo Django.

## 4. Colocar usuários em grupos

Acesse:

```text
/admin/
```

Depois siga:

1. Entre com o superusuário.
2. Abra `Usuários`.
3. Escolha o usuário.
4. Em `Grupos`, selecione `cliente`, `atendente` ou `gerente`.
5. Salve.

## 5. Login

Tela de login do projeto:

```text
/entrar/
```

Logout:

```text
/sair/
```

## 6. CRUD de produtos

Rotas criadas no app `loja`:

- `GET /produtos/`: lista administrativa de produtos.
- `GET/POST /produtos/novo/`: cadastro de produto.
- `GET/POST /produtos/<id>/editar/`: atualização de produto.
- `GET/POST /produtos/<id>/excluir/`: exclusão de produto.

## 7. CRUD de clientes

Rotas criadas no app `clientes`:

- `GET /clientes/`: lista administrativa de clientes.
- `GET/POST /clientes/novo/`: cadastro de cliente.
- `GET/POST /clientes/<id>/editar/`: atualização de cliente.
- `GET/POST /clientes/<id>/excluir/`: exclusão de cliente.

## 8. Regras de permissão do CRUD

- Usuário anônimo: enviado para `/entrar/`.
- Usuário no grupo `cliente`: enviado para acesso negado ao tentar abrir o CRUD.
- Usuário no grupo `atendente`: pode listar e cadastrar produtos e clientes.
- Usuário no grupo `gerente`: pode listar, cadastrar, editar e excluir produtos e clientes.
- Superusuário: pode listar, cadastrar, editar e excluir produtos e clientes.

## 9. Arquivos principais alterados

- `loja/forms.py`: formulário nativo `ProdutoForm`.
- `loja/views.py`: CRUD nativo com `ListView`, `CreateView`, `UpdateView` e `DeleteView`.
- `loja/urls.py`: rotas do CRUD.
- `loja/migrations/0002_cria_grupos_permissoes_produto.py`: criação dos grupos e permissões.
- `loja/templates/loja/produto_list.html`: listagem administrativa.
- `loja/templates/loja/produto_form.html`: formulário de cadastro e edição.
- `loja/templates/loja/produto_confirm_delete.html`: confirmação de exclusão.
- `clientes/forms.py`: formulário nativo `ClienteForm`.
- `clientes/views.py`: CRUD nativo de clientes com `ListView`, `CreateView`, `UpdateView` e `DeleteView`.
- `clientes/urls.py`: rotas do CRUD de clientes.
- `clientes/templates/clientes/index.html`: listagem administrativa de clientes.
- `clientes/templates/clientes/cliente_form.html`: formulário de cadastro e edição.
- `clientes/templates/clientes/cliente_confirm_delete.html`: confirmação de exclusão.
- `templates/components/_navbar.html`: links administrativos conforme permissão.
- `templates/acesso_negado.html`: link de retorno corrigido para a home.

## 10. Rodar o servidor local

```bash
python3 manage.py runserver
```

Depois acesse:

```text
http://127.0.0.1:8000/
```
