from django.db import migrations  # Passo 1: importa o sistema nativo de migrations do Django.


def criar_grupos_e_permissoes(apps, schema_editor):  # Passo 2: define a função executada ao aplicar a migration.
    Group = apps.get_model("auth", "Group")  # Passo 3: busca o modelo histórico de grupos do Django.
    Permission = apps.get_model("auth", "Permission")  # Passo 4: busca o modelo histórico de permissões do Django.
    ContentType = apps.get_model("contenttypes", "ContentType")  # Passo 5: busca o modelo histórico de tipos de conteúdo.

    produto_content_type, _ = ContentType.objects.get_or_create(  # Passo 6: garante o ContentType do modelo Produto.
        app_label="categorias",  # Passo 7: informa o app onde Produto está cadastrado.
        model="produto",  # Passo 8: informa o nome técnico do modelo em letras minúsculas.
    )

    permissoes_produto = {}  # Passo 9: cria um dicionário para guardar as permissões de Produto.
    nomes_permissoes = {  # Passo 10: lista as permissões nativas usadas no CRUD.
        "add_produto": "Can add produto",  # Passo 11: permissão para cadastrar produtos.
        "change_produto": "Can change produto",  # Passo 12: permissão para atualizar produtos.
        "delete_produto": "Can delete produto",  # Passo 13: permissão para excluir produtos.
        "view_produto": "Can view produto",  # Passo 14: permissão para visualizar produtos no painel.
    }

    for codename, name in nomes_permissoes.items():  # Passo 15: percorre cada permissão necessária.
        permissao, _ = Permission.objects.get_or_create(  # Passo 16: cria a permissão caso ela ainda não exista.
            codename=codename,  # Passo 17: define o código usado por permission_required.
            content_type=produto_content_type,  # Passo 18: vincula a permissão ao modelo Produto.
            defaults={"name": name},  # Passo 19: define o nome legível da permissão.
        )
        permissoes_produto[codename] = permissao  # Passo 20: guarda a permissão para aplicar aos grupos.

    cliente, _ = Group.objects.get_or_create(name="cliente")  # Passo 21: cria ou reaproveita o grupo cliente.
    atendente, _ = Group.objects.get_or_create(name="atendente")  # Passo 22: cria ou reaproveita o grupo atendente.
    gerente, _ = Group.objects.get_or_create(name="gerente")  # Passo 23: cria ou reaproveita o grupo gerente.

    todas_permissoes_produto = list(permissoes_produto.values())  # Passo 24: agrupa todas as permissões do CRUD.
    cliente.permissions.remove(*todas_permissoes_produto)  # Passo 25: garante que cliente não tenha acesso ao CRUD de produtos.

    atendente.permissions.add(permissoes_produto["add_produto"], permissoes_produto["view_produto"])  # Passo 26: permite atendente cadastrar e listar.
    atendente.permissions.remove(permissoes_produto["change_produto"], permissoes_produto["delete_produto"])  # Passo 27: bloqueia edição e exclusão para atendente.

    gerente.permissions.add(*todas_permissoes_produto)  # Passo 28: permite gerente cadastrar, listar, atualizar e excluir.
    # Passo 29: superusuários não entram em grupo porque o Django já concede todas as permissões a is_superuser=True.


def desfazer_sem_apagar_grupos(apps, schema_editor):  # Passo 30: define reversão conservadora da migration.
    # Passo 31: não apagamos grupos na reversão para não remover vínculos de usuários existentes.
    return None  # Passo 32: finaliza a reversão sem alterar dados.


class Migration(migrations.Migration):  # Passo 33: declara a migration do app loja.
    dependencies = [  # Passo 34: define a ordem necessária para tabelas e modelo existirem.
        ("auth", "0012_alter_user_first_name_max_length"),  # Passo 35: garante tabelas de grupos e permissões.
        ("contenttypes", "0002_remove_content_type_name"),  # Passo 36: garante tabela de ContentType.
        ("categorias", "0003_produto_imagem"),  # Passo 37: garante que Produto já foi criado.
        ("loja", "0001_initial"),  # Passo 38: garante que a primeira migration do app loja já foi aplicada.
    ]

    operations = [  # Passo 39: lista as operações executadas por esta migration.
        migrations.RunPython(criar_grupos_e_permissoes, desfazer_sem_apagar_grupos),  # Passo 40: executa a criação/ajuste de grupos.
    ]
