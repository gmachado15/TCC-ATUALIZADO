document.addEventListener('DOMContentLoaded', () => {
    const btnEntrar = document.getElementById('btn-entrar');

    btnEntrar.addEventListener('click', async (e) => {
        e.preventDefault();

        const email = document.getElementById('email').value.trim();
        const senha = document.getElementById('senha').value.trim();

        try {
            const response = await fetch('/login', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email, senha })
            });

            const data = await response.json();

            if (data.success) {
                // Se o login for OK, o Flask já criou a sessão (login_user)
                window.location.href = "/dashboard";
            } else {
                alert(data.message || "E-mail ou senha incorretos.");
            }
        } catch (error) {
            alert("Erro de conexão com o servidor.");
        }
    });
});