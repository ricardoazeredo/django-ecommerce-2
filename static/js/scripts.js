document.addEventListener('DOMContentLoaded', () => {
    
    const botaoAlerta = document.getElementById('btn-alerta');
    if(botaoAlerta){
        botaoAlerta.addEventListener('click', () => {
            alert('Olá! O JavaScript no Django está funcionando perfeitamente.')
        });
    }

    const popup = document.getElementById('meuPopup')
    const modal = new bootstrap.Modal(popup)
    let popupDisparado = false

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


