/**
 * formatação automática de dinheiro, estilo Pix.
 * Você só digita números, os dois últimos dígitos viram os centavos.
 *   1 -> 0,01 | 12 -> 0,12 | 123 -> 1,23 | 123456 -> 1.234,56
 */
function formatarMoeda(input) {
    // Mantém só os dígitos (limita a 11 para não estourar o valor)
    const digitos = input.value.replace(/\D/g, '').slice(0, 11);
    if (digitos === '') {
        input.value = '';
        return;
    }
    const valor = Number(digitos) / 100;
    input.value = valor.toLocaleString('pt-BR', {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    });
}
document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('.campo-moeda').forEach(function (input) {
        input.addEventListener('input', function () {
            formatarMoeda(input);
        });
        // Formata valores que já vêm preenchidos (modais de edição)
        formatarMoeda(input);
    });
});