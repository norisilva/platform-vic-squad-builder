// Busca client side de docs/, SPEC-054. Espera Fuse.js (assets/fuse.min.js)
// e o indice (assets/search-index.js, window.SEARCH_INDEX) carregados antes
// deste script. Progressive enhancement, mesmo principio de site.js, se
// qualquer um dos dois faltar ou vier vazio o botao de busca simplesmente
// nao aparece, o resto da pagina continua navegavel do jeito de sempre.
(function () {
  if (typeof Fuse === 'undefined' || !Array.isArray(window.SEARCH_INDEX) || !window.SEARCH_INDEX.length) return;

  var nav = document.querySelector('.topnav');
  if (!nav) return;

  // Mesma normalizacao de scripts/gerar_indice_busca_docs.py, decompoe pra
  // NFD e descarta marca de combinacao. Preserva posicao caractere a
  // caractere em relacao ao texto original, por isso o indice de destaque
  // calculado contra o campo normalizado continua valido quando aplicado de
  // volta sobre o texto com acento pra exibir o trecho encontrado.
  function normalizar(texto) {
    return texto.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  }

  function escapeHtml(texto) {
    return texto.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  function destacar(texto, indices) {
    if (!indices || !indices.length) return escapeHtml(texto);
    var partes = [];
    var cursor = 0;
    indices.slice().sort(function (a, b) { return a[0] - b[0]; }).forEach(function (par) {
      var inicio = par[0], fim = par[1] + 1;
      if (inicio < cursor) return;
      partes.push(escapeHtml(texto.slice(cursor, inicio)));
      partes.push('<mark>' + escapeHtml(texto.slice(inicio, fim)) + '</mark>');
      cursor = fim;
    });
    partes.push(escapeHtml(texto.slice(cursor)));
    return partes.join('');
  }

  function matchIndices(matches, chave) {
    if (!matches) return null;
    for (var i = 0; i < matches.length; i++) {
      if (matches[i].key === chave) return matches[i].indices;
    }
    return null;
  }

  var fuse = new Fuse(window.SEARCH_INDEX, {
    keys: [
      { name: 'headingNorm', weight: 0.5 },
      { name: 'textNorm', weight: 0.3 },
      { name: 'pageTitleNorm', weight: 0.2 }
    ],
    includeMatches: true,
    threshold: 0.35,
    ignoreLocation: true,
    minMatchCharLength: 2
  });

  function searchIcon() {
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><line x1="19" y1="19" x2="15.5" y2="15.5"/></svg>';
  }
  function closeIcon() {
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="5" y1="5" x2="19" y2="19"/><line x1="19" y1="5" x2="5" y2="19"/></svg>';
  }

  var trigger = document.createElement('button');
  trigger.type = 'button';
  trigger.className = 'search-trigger';
  trigger.setAttribute('aria-haspopup', 'dialog');
  trigger.setAttribute('aria-expanded', 'false');
  trigger.innerHTML = searchIcon() + '<span>Buscar</span><span class="kbd">/</span>';
  nav.appendChild(trigger);

  var overlay = document.createElement('div');
  overlay.className = 'search-overlay';
  overlay.setAttribute('role', 'dialog');
  overlay.setAttribute('aria-modal', 'true');
  overlay.setAttribute('aria-label', 'Buscar na documentacao');
  overlay.hidden = true;
  overlay.innerHTML =
    '<div class="search-backdrop" data-search-close></div>' +
    '<div class="search-panel">' +
    '<div class="search-field">' + searchIcon() +
    '<input type="text" id="search-input" placeholder="Buscar na documentacao" autocomplete="off" aria-label="Buscar na documentacao">' +
    '<button type="button" class="search-close" data-search-close aria-label="Fechar busca">' + closeIcon() + '</button>' +
    '</div>' +
    '<div class="search-results" id="search-results" role="listbox"></div>' +
    '<div class="search-empty" id="search-empty" hidden>Nenhum resultado encontrado.</div>' +
    '<div class="search-hint"><span>Enter abre</span><span>Esc fecha</span><span>&uarr;&darr; navega</span></div>' +
    '</div>';
  document.body.appendChild(overlay);

  var input = overlay.querySelector('#search-input');
  var resultsEl = overlay.querySelector('#search-results');
  var emptyEl = overlay.querySelector('#search-empty');
  var activeIndex = -1;
  var currentCount = 0;

  function setActive(index) {
    var links = resultsEl.querySelectorAll('.search-result');
    links.forEach(function (el) { el.classList.remove('active'); });
    activeIndex = index;
    if (index >= 0 && links[index]) {
      links[index].classList.add('active');
      links[index].scrollIntoView({ block: 'nearest' });
    }
  }

  function render(resultados) {
    currentCount = resultados.length;
    resultsEl.innerHTML = '';
    emptyEl.hidden = !input.value.trim() || resultados.length > 0;

    var ordem = [];
    var grupos = {};
    resultados.forEach(function (r) {
      if (!grupos[r.item.page]) {
        grupos[r.item.page] = { pageTitle: r.item.pageTitle, itens: [] };
        ordem.push(r.item.page);
      }
      grupos[r.item.page].itens.push(r);
    });

    var indiceGlobal = 0;
    ordem.forEach(function (pagina) {
      var grupo = grupos[pagina];
      var grupoEl = document.createElement('div');
      grupoEl.className = 'search-group';
      var label = document.createElement('div');
      label.className = 'search-group-label';
      label.textContent = grupo.pageTitle;
      grupoEl.appendChild(label);

      grupo.itens.forEach(function (r) {
        var a = document.createElement('a');
        a.className = 'search-result';
        a.href = r.item.page + '#' + r.item.id;
        a.setAttribute('role', 'option');
        a.dataset.index = String(indiceGlobal);
        var headingHtml = destacar(r.item.heading, matchIndices(r.matches, 'headingNorm'));
        var textoHtml = destacar(r.item.text, matchIndices(r.matches, 'textNorm'));
        a.innerHTML = '<div class="heading">' + headingHtml + '</div><div class="snippet">' + textoHtml + '</div>';
        (function (idx) {
          a.addEventListener('mouseenter', function () { setActive(idx); });
        })(indiceGlobal);
        grupoEl.appendChild(a);
        indiceGlobal++;
      });
      resultsEl.appendChild(grupoEl);
    });

    setActive(resultados.length ? 0 : -1);
  }

  function runSearch() {
    var termo = input.value.trim();
    if (!termo) {
      render([]);
      return;
    }
    render(fuse.search(normalizar(termo)).slice(0, 20));
  }

  function open() {
    overlay.hidden = false;
    trigger.setAttribute('aria-expanded', 'true');
    input.value = '';
    render([]);
    emptyEl.hidden = true;
    window.setTimeout(function () { input.focus(); }, 0);
    document.addEventListener('keydown', onKeydown, true);
  }

  function close() {
    overlay.hidden = true;
    trigger.setAttribute('aria-expanded', 'false');
    document.removeEventListener('keydown', onKeydown, true);
    trigger.focus();
  }

  function onKeydown(e) {
    if (e.key === 'Escape') {
      e.preventDefault();
      close();
      return;
    }
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      if (currentCount) setActive(Math.min(activeIndex + 1, currentCount - 1));
      return;
    }
    if (e.key === 'ArrowUp') {
      e.preventDefault();
      if (currentCount) setActive(Math.max(activeIndex - 1, 0));
      return;
    }
    if (e.key === 'Enter') {
      var links = resultsEl.querySelectorAll('.search-result');
      if (activeIndex >= 0 && links[activeIndex]) {
        e.preventDefault();
        window.location.href = links[activeIndex].getAttribute('href');
      }
    }
  }

  trigger.addEventListener('click', open);
  input.addEventListener('input', runSearch);
  overlay.querySelectorAll('[data-search-close]').forEach(function (el) {
    el.addEventListener('click', close);
  });

  document.addEventListener('keydown', function (e) {
    if (!overlay.hidden) return;
    var alvo = e.target;
    var emCampo = alvo && (alvo.tagName === 'INPUT' || alvo.tagName === 'TEXTAREA' || alvo.isContentEditable);
    if (emCampo) return;
    if (e.key === '/' || ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k')) {
      e.preventDefault();
      open();
    }
  });
})();
