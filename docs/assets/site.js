// Botao de copiar pra todo bloco <pre> das paginas de docs/, exceto diagrama Mermaid.
// Progressive enhancement, sem dependencia externa, se o navegador nao suportar
// Clipboard API o bloco de codigo continua legivel e selecionavel manualmente.
(function () {
  function copyIcon() {
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" '
      + 'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
      + '<rect x="8" y="8" width="12" height="12" rx="2"/>'
      + '<path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/>'
      + '</svg>';
  }

  function attachCopyButton(pre) {
    if (!navigator.clipboard || pre.closest('.code-block') || pre.classList.contains('mermaid')) return;

    var wrap = document.createElement('div');
    wrap.className = 'code-block';
    pre.parentNode.insertBefore(wrap, pre);
    wrap.appendChild(pre);

    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'copy-btn';
    btn.setAttribute('aria-label', 'Copiar comando');
    btn.innerHTML = copyIcon() + '<span>Copiar</span>';

    btn.addEventListener('click', function () {
      navigator.clipboard.writeText(pre.textContent.trim()).then(function () {
        btn.classList.add('copied');
        btn.querySelector('span').textContent = 'Copiado';
        window.clearTimeout(btn._resetTimer);
        btn._resetTimer = window.setTimeout(function () {
          btn.classList.remove('copied');
          btn.querySelector('span').textContent = 'Copiar';
        }, 1800);
      });
    });

    wrap.appendChild(btn);
  }

  document.querySelectorAll('pre').forEach(attachCopyButton);
})();
