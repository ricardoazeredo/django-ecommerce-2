# Django Ecommerce 2

Projeto Django com loja, categorias, clientes, login e CRUD nativo de produtos com permissões por grupos.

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
- `atendente`: possui `add_produto` e `view_produto`, então pode acessar a lista administrativa e cadastrar produtos.
- `gerente`: possui `add_produto`, `view_produto`, `change_produto` e `delete_produto`, então pode cadastrar, atualizar e excluir produtos.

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

## 7. Regras de permissão do CRUD

- Usuário anônimo: enviado para `/entrar/`.
- Usuário no grupo `cliente`: enviado para acesso negado ao tentar abrir o CRUD.
- Usuário no grupo `atendente`: pode listar e cadastrar produtos.
- Usuário no grupo `gerente`: pode listar, cadastrar, editar e excluir produtos.
- Superusuário: pode listar, cadastrar, editar e excluir produtos.

## 8. Arquivos principais alterados

- `loja/forms.py`: formulário nativo `ProdutoForm`.
- `loja/views.py`: CRUD nativo com `ListView`, `CreateView`, `UpdateView` e `DeleteView`.
- `loja/urls.py`: rotas do CRUD.
- `loja/migrations/0002_cria_grupos_permissoes_produto.py`: criação dos grupos e permissões.
- `loja/templates/loja/produto_list.html`: listagem administrativa.
- `loja/templates/loja/produto_form.html`: formulário de cadastro e edição.
- `loja/templates/loja/produto_confirm_delete.html`: confirmação de exclusão.
- `templates/components/_navbar.html`: link para gerenciamento de produtos conforme permissão.
- `templates/acesso_negado.html`: link de retorno corrigido para a home.

## 9. Rodar o servidor local

```bash
python3 manage.py runserver
```

Depois acesse:

```text
http://127.0.0.1:8000/
```
