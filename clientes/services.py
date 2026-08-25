import json  # Converte a resposta textual das APIs de CEP para dicionário Python.
from urllib.error import HTTPError, URLError  # Representam erros HTTP e falhas de rede/DNS nas chamadas externas.
from urllib.request import urlopen  # Faz requisições HTTP sem depender da biblioteca externa requests.
from typing import Optional, Dict, Any  # Documentam os tipos esperados de retorno e payload.


class CepServiceError(Exception):
    pass


class BrasilAPIService:
    BRASIL_API_URLS = [
        "https://brasilapi.com.br/api/cep/v2/{cep}",
        "https://brasilapi.com.br/api/cep/v1/{cep}",
    ]
    VIA_CEP_URL = "https://viacep.com.br/ws/{cep}/json/"

    @classmethod
    def buscar_cep(cls, cep: str) -> Optional[Dict[str, Any]]:
        # Higieniza o CEP mantendo apenas números
        cep_limpo = "".join(filter(str.isdigit, str(cep)))
        
        if len(cep_limpo) != 8:
            return None

        urls = [url.format(cep=cep_limpo) for url in cls.BRASIL_API_URLS]
        urls.append(cls.VIA_CEP_URL.format(cep=cep_limpo))
        houve_falha_de_servico = False

        for url in urls:
            try:
                dados = cls._consultar_url(url)
            except CepServiceError:
                houve_falha_de_servico = True
                continue

            if dados and not dados.get("erro"):
                return dados

        if houve_falha_de_servico:
            raise CepServiceError("Serviços de CEP indisponíveis.")

        return None

    @staticmethod
    def _consultar_url(url: str) -> Optional[Dict[str, Any]]:
        try:
            # Timeout curto para não prender o worker WSGI
            with urlopen(url, timeout=5.0) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as erro:
            if erro.code == 404:
                return None
            raise CepServiceError from erro
        except (URLError, TimeoutError, json.JSONDecodeError) as erro:
            raise CepServiceError from erro
