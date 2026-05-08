document.addEventListener('DOMContentLoaded', () => {
    const btnCadastrar = document.getElementById('btn-cadastrar');

    btnCadastrar.addEventListener('click', async (e) => {
        e.preventDefault(); // Evita o recarregamento da página

        const nome = document.getElementById('nome').value.trim();
        const email = document.getElementById('email').value.trim();
        const senha = document.getElementById('senha').value.trim();
        const confirmar = document.getElementById('confirmar_senha').value.trim();

        // Validações básicas
        if (!nome || !email || !senha) {
            alert("Todos os campos são obrigatórios!");
            return;
        }

        if (senha !== confirmar) {
            alert("As senhas não coincidem!");
            return;
        }

        try {
            // Envia os dados para a rota @app.route('/cadastro')
            const response = await fetch('/cadastro', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ nome, email, senha })
            });

            const data = await response.json();

            if (response.ok && data.success) {
                alert("Cadastro realizado com sucesso!");
                window.location.href = "/login"; // Redireciona para o login do Flask
            } else {
                alert(data.erro || "Erro ao cadastrar. Verifique se o e-mail já existe.");
            }
        } catch (error) {
            console.error("Erro:", error);
            alert("Erro ao conectar com o servidor Flask.");
        }
    });
});