// Botão "copiar" dos blocos de código. Sem dependências, sem rastreio.
document.querySelectorAll('.codigo').forEach(function (bloco) {
  var botao = bloco.querySelector('.copiar');
  var pre = bloco.querySelector('pre');
  if (!botao || !pre) return;
  botao.addEventListener('click', function () {
    var texto = pre.innerText.replace(/\n$/, '');
    var feito = function (msg) {
      botao.textContent = msg;
      setTimeout(function () { botao.textContent = 'copiar'; }, 1600);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(texto).then(function () { feito('copiado'); }, function () { feito('erro'); });
    } else {
      feito('erro');
    }
  });
});
