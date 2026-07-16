document.addEventListener('DOMContentLoaded', () => {
    console.log('Django e JavaScript integrados com sucesso!');

    const botaoAlerta = document.getElementById('btn-alerta');
    if(botaoAlerta){
        botaoAlerta.addEventListener('click', () => {
            alert('Olá! O JavaScript no Django está funcionando perfeitamente.')
        });
    }
})

