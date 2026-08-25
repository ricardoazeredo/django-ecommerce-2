document.addEventListener('DOMContentLoaded', () => {
    inicializarBuscaCep();
    
    const botaoAlerta = document.getElementById('btn-alerta');
    if(botaoAlerta){
        botaoAlerta.addEventListener('click', () => {
            alert('Olá! O JavaScript no Django está funcionando perfeitamente.')
        });
    }

    const popup = document.getElementById('meuPopup')
    const modal = new bootstrap.Modal(popup)
    let popupDisparado = false
    let ultimaPosicaoY = 0

    document.addEventListener('mousemove', (e) => {
        ultimaPosicaoY = e.clientY;
    })

    document.addEventListener('mouseout', (e) => {
        const saiuPelaJanela = !e.relatedTarget && !e.toElement;
        const saiuPeloTopo = e.clientY <= 200;
        const vinhaSubindo = ultimaPosicaoY > e.clientY
        // console.log(`saiuPelaJanela: ${saiuPelaJanela} - saiuPeloTopo: ${saiuPeloTopo} - vinhaSubindo: ${vinhaSubindo} - popDisparado: ${popupDisparado}`)

        if(saiuPelaJanela && saiuPeloTopo && vinhaSubindo && !popupDisparado) {
            modal.show()
            popupDisparado = true
        }


    })
})

function inicializarBuscaCep() {
    const cepInput = document.getElementById('id_cep');
    const enderecoInput = document.getElementById('id_endereco');
    const form = cepInput ? cepInput.closest('form') : null;
    const feedback = document.getElementById('cep-feedback');

    if (!cepInput || !enderecoInput || !form) {
        return;
    }

    const urlTemplate = form.dataset.cepUrlTemplate;
    let debounceId = null;
    let ultimoCepConsultado = '';
    let controller = null;

    cepInput.addEventListener('input', () => {
        const cepLimpo = limparCep(cepInput.value);
        cepInput.value = formatarCep(cepLimpo);

        clearTimeout(debounceId);

        if (cepLimpo.length < 8) {
            ultimoCepConsultado = '';
            atualizarFeedback(feedback, '');
            return;
        }

        if (cepLimpo === ultimoCepConsultado) {
            return;
        }

        debounceId = setTimeout(() => {
            buscarCep(cepLimpo, urlTemplate, enderecoInput, feedback, controller)
                .then((novoController) => {
                    controller = novoController;
                    ultimoCepConsultado = cepLimpo;
                });
        }, 350);
    });
}

async function buscarCep(cep, urlTemplate, enderecoInput, feedback, controllerAnterior) {
    if (!urlTemplate) {
        atualizarFeedback(feedback, 'Rota de consulta de CEP não configurada.', true);
        return controllerAnterior;
    }

    if (controllerAnterior) {
        controllerAnterior.abort();
    }

    const controller = new AbortController();
    const url = urlTemplate.replace('00000000', cep);

    atualizarFeedback(feedback, 'Buscando CEP...');

    try {
        const response = await fetch(url, {
            method: 'GET',
            headers: { 'Accept': 'application/json' },
            signal: controller.signal,
        });

        if (!response.ok) {
            const erro = await lerErroCep(response);
            atualizarFeedback(feedback, erro || 'CEP não encontrado.', true);
            return controller;
        }

        const dados = await response.json();
        const endereco = dados.endereco || montarEndereco(dados);

        if (!endereco) {
            atualizarFeedback(feedback, 'CEP encontrado, mas sem endereço completo.', true);
            return controller;
        }

        enderecoInput.value = endereco;
        atualizarFeedback(feedback, 'Endereço preenchido pelo CEP.');
        return controller;
    } catch (error) {
        if (error.name !== 'AbortError') {
            atualizarFeedback(feedback, 'Não foi possível consultar o CEP agora.', true);
        }

        return controller;
    }
}

async function lerErroCep(response) {
    try {
        const dados = await response.json();
        return dados.erro;
    } catch (error) {
        return '';
    }
}

function limparCep(valor) {
    return String(valor || '').replace(/\D/g, '').slice(0, 8);
}

function formatarCep(cep) {
    if (cep.length <= 5) {
        return cep;
    }

    return `${cep.slice(0, 5)}-${cep.slice(5)}`;
}

function montarEndereco(dados) {
    if (dados.endereco) {
        return dados.endereco;
    }

    const partes = [
        dados.street || dados.logradouro,
        dados.neighborhood || dados.bairro,
        montarCidadeEstado(dados),
    ];

    return partes.filter(Boolean).join(', ');
}

function montarCidadeEstado(dados) {
    const cidade = dados.city || dados.localidade;
    const estado = dados.state || dados.uf;

    if (cidade && estado) {
        return `${cidade} - ${estado}`;
    }

    return cidade || estado;
}

function atualizarFeedback(elemento, mensagem, erro = false) {
    if (!elemento) {
        return;
    }

    elemento.textContent = mensagem;
    elemento.classList.toggle('text-danger', erro);
    elemento.classList.toggle('text-success', Boolean(mensagem) && !erro);
}
