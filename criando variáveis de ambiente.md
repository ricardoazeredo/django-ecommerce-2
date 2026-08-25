# Criando variáveis de ambiente

Este documento registra o processo usado para criar e carregar variáveis de ambiente no projeto Django.

## 1. Criar o arquivo `.env`

Na raiz do projeto, crie um arquivo chamado `.env`.

Exemplo usado neste projeto:

```env
SECRET_KEY=django-insecure-+it9fp%&lz($a$_si0@pif#!*tjw5#&ku4a+l0f_^*09jmqbug
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1,django-ecommerce-2-gt5o.onrender.com
CSRF_TRUSTED_ORIGINS=https://django-ecommerce-2-gt5o.onrender.com
```

## 2. Garantir que o `.env` não será versionado

O arquivo `.gitignore` já contém as seguintes linhas:

```gitignore
.env
.env.*
```

Isso evita que chaves, senhas e outras configurações sensíveis sejam enviadas para o Git.

## 3. Carregar o `.env` no Django

No arquivo `core/settings.py`, foi criado um carregador simples usando apenas a biblioteca padrão do Python:

```python
def load_env_file(path):
    if not path.exists():
        return

    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue

        key, value = line.split('=', 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))
```

Depois, o arquivo `.env` é carregado com:

```python
load_env_file(BASE_DIR / '.env')
```

## 4. Criar funções auxiliares

Foram criadas funções para converter valores vindos do `.env`:

```python
def env_bool(name, default=False):
    return os.getenv(name, str(default)).lower() in ('1', 'true', 'yes', 'on')


def env_list(name, default=''):
    return [item.strip() for item in os.getenv(name, default).split(',') if item.strip()]
```

A função `env_bool` transforma textos como `True`, `1`, `yes` e `on` em valores booleanos.

A função `env_list` transforma textos separados por vírgula em listas Python.

## 5. Usar as variáveis no `settings.py`

As configurações principais passaram a ler valores do ambiente:

```python
SECRET_KEY = os.getenv('SECRET_KEY', 'django-insecure-+it9fp%&lz($a$_si0@pif#!*tjw5#&ku4a+l0f_^*09jmqbug')

DEBUG = env_bool('DEBUG', True)

ALLOWED_HOSTS = env_list('ALLOWED_HOSTS', 'localhost,127.0.0.1,django-ecommerce-2-gt5o.onrender.com')

CSRF_TRUSTED_ORIGINS = env_list('CSRF_TRUSTED_ORIGINS', 'https://django-ecommerce-2-gt5o.onrender.com')
```

Cada configuração possui um valor padrão. Assim, o projeto ainda consegue iniciar mesmo se o arquivo `.env` não existir.

## 6. Validar a configuração

Depois das alterações, execute:

```bash
python3 manage.py check
```

O resultado esperado é:

```text
System check identified no issues (0 silenced).
```

## 7. Boas práticas

- Não envie o arquivo `.env` para o repositório.
- Em produção, use uma `SECRET_KEY` diferente da usada localmente.
- Em produção, defina `DEBUG=False`.
- Evite usar `*` em `ALLOWED_HOSTS`.
- Configure `ALLOWED_HOSTS` e `CSRF_TRUSTED_ORIGINS` com os domínios reais do ambiente.
