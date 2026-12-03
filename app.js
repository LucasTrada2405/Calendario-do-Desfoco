const $ = (id) => document.getElementById(id);
const CHAVE = "agenda-do-desfoco";

let eventos = carregar();
let selecionado, ano, mes, editando = null;

function carregar() {
  try { return JSON.parse(localStorage.getItem(CHAVE)) || []; }
  catch { return []; }
}

function gravar() {
  try { localStorage.setItem(CHAVE, JSON.stringify(eventos)); }
  catch { alert("Não foi possível salvar neste navegador."); }
}

function eventosDo(n) {
  return eventos
    .filter((e) => e.n === n || (e.anual && n > e.n && (n - e.n) % 364 === 0))
    .sort((a, b) => a.hora.localeCompare(b.hora));
}

function criar(tag, texto, classe) {
  const el = document.createElement(tag);
  el.textContent = texto;
  if (classe) el.className = classe;
  return el;
}

function selecionar(n) {
  selecionado = n;
  ({ ano, mes } = JSON.parse(window.desfoco(n)));
  limparFormulario();
  desenhar();
}

function desenhar() {
  const dados = JSON.parse(window.desfocoMes(ano, mes));
  const hoje = window.desfocoHoje();

  $("titulo").textContent = dados.titulo;
  $("semana").replaceChildren(...dados.semana.map((s) => criar("span", s)));
  $("dias").replaceChildren(...dados.dias.map((d) => {
    const botao = criar("button", "", "dia");
    botao.append(criar("strong", d.dia), criar("small", d.curta));
    const total = eventosDo(d.n).length;
    if (total) botao.append(criar("span", total, "marca"));
    if (d.n === hoje) botao.classList.add("hoje");
    if (d.n === selecionado) botao.classList.add("selecionado");
    if (d.feriado) botao.classList.add("feriado");
    botao.setAttribute("aria-label", `${d.cd}, ${total} evento(s)`);
    botao.onclick = () => selecionar(d.n);
    return botao;
  }));

  const dia = JSON.parse(window.desfoco(selecionado));
  $("data-cd").textContent = dia.cd;
  $("data-cg").textContent = dia.cg + (dia.feriado ? ` • ${dia.feriado}` : "");

  const itens = eventosDo(selecionado).map((e) => {
    const li = document.createElement("li");
    li.append(criar("strong", `${e.hora ? e.hora + " - " : ""}${e.nome}`));
    if (e.descricao) li.append(criar("p", e.descricao));
    
    const divBotoes = document.createElement("div");
    divBotoes.className = "form-actions";
    divBotoes.style.marginTop = "6px";

    const editar = criar("button", "Editar", "secondary-btn");
    editar.style.fontSize = "0.75rem";
    editar.onclick = () => {
      editando = e.id;
      $("nome").value = e.nome;
      $("hora").value = e.hora;
      $("descricao").value = e.descricao;
      $("anual").checked = e.anual;
      $("salvar").textContent = "Salvar";
      $("cancelar").hidden = false;
      $("nome").focus();
    };

    const apagar = criar("button", "Apagar", "secondary-btn");
    apagar.style.fontSize = "0.75rem";
    apagar.onclick = () => {
      const aviso = e.anual ? " (todas as repetições)" : "";
      if (!confirm(`Apagar "${e.nome}"${aviso}?`)) return;
      eventos = eventos.filter((x) => x.id !== e.id);
      gravar();
      limparFormulario();
      desenhar();
    };

    divBotoes.append(editar, apagar);
    li.append(divBotoes);
    return li;
  });
  $("eventos").replaceChildren(...(itens.length ? itens : [criar("li", "Nenhum evento neste dia.")]));
  atualizarAgendaGlobal();
}

function atualizarAgendaGlobal() {
  const container = $("lista-global-eventos");
  if (!container) return;
  if (!eventos.length) {
    container.innerHTML = "<p>Nenhum evento criado na agenda ainda.</p>";
    return;
  }
  container.replaceChildren(...eventos.map(e => {
    const div = document.createElement("div");
    div.className = "event-list";
    div.style.marginBottom = "8px";
    div.innerHTML = `<strong>${e.nome}</strong> ${e.hora ? '(' + e.hora + ')' : ''} <br><small>${e.descricao || ''}</small>`;
    return div;
  }));
}

function limparFormulario() {
  editando = null;
  $("formulario").reset();
  $("salvar").textContent = "Adicionar";
  $("cancelar").hidden = true;
}

function mudarMes(passo) {
  const total = ano * 13 + (mes - 1) + passo;
  const novoAno = Math.floor(total / 13);
  if (novoAno < -1900 || novoAno > 5800) return;
  selecionado = novoAno * 364 + (total - novoAno * 13) * 28;
  selecionar(selecionado);
}

function configurarAbas() {
  const botoes = document.querySelectorAll(".tab-btn");
  botoes.forEach(btn => {
    btn.onclick = () => {
      botoes.forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      document.querySelectorAll(".view").forEach(v => {
        v.hidden = true;
      });
      const alvo = $(btn.dataset.target);
      if (alvo) alvo.hidden = false;
    };
  });
}

window.iniciarAgenda = () => {
  configurarAbas();
  $("anterior").onclick = () => mudarMes(-1);
  $("proximo").onclick = () => mudarMes(1);
  $("ir-hoje").onclick = () => selecionar(window.desfocoHoje());
  $("cancelar").onclick = limparFormulario;
  
  $("busca").onchange = (ev) => {
    const v = ev.target.value;
    if (v) selecionar(window.desfocoData(v));
  };

  $("formulario").onsubmit = (ev) => {
    ev.preventDefault();
    const nome = $("nome").value.trim();
    if (!nome) return;
    const campos = {
      nome, hora: $("hora").value,
      descricao: $("descricao").value.trim(), anual: $("anual").checked,
    };
    const antigo = eventos.find((e) => e.id === editando);
    if (antigo) Object.assign(antigo, campos);
    else eventos.push({ id: `${Date.now()}-${Math.random()}`, n: selecionado, ...campos });
    gravar();
    limparFormulario();
    desenhar();
  };

  $("agenda").hidden = false;
  selecionar(window.desfocoHoje());
  $("hoje").textContent = "Hoje: " + JSON.parse(window.desfoco(selecionado)).cd;
};

// Funções da Calculadora Bidirecional
window.converterCGparaCD = () => {
  const val = $("input-cg-conv").value;
  if (!val) {
    $("res-cg-cd").textContent = "Selecione uma data gregoriana.";
    return;
  }
  const dias = window.desfocoData(val);
  const info = JSON.parse(window.desfoco(dias));
  $("res-cg-cd").textContent = `Resultado C.D.: ${info.cd} (Data Gregoriana: ${info.cg})`;
};

window.converterCDparaCG = () => {
  const d = parseInt($("input-cd-dia").value);
  const m = parseInt($("input-cd-mes").value);
  const a = parseInt($("input-cd-ano").value);
  const ori = $("input-cd-ori").value;

  if (isNaN(d) || isNaN(m) || isNaN(a)) {
    $("res-cd-cg").textContent = "Preencha dia, mês e ano corretamente.";
    return;
  }

  // Cálculo inverso para obter o número de dias absolutos (n)
  let anoCalc = (ori === "aq") ? -Math.abs(a) : Math.abs(a);
  const n = anoCalc * 364 + (m - 1) * 28 + (d - 1);

  const info = JSON.parse(window.desfoco(n));
  $("res-cd-cg").textContent = `Data Gregoriana equivalente: ${info.cg}`;
};

window.calcularRegressivaCompleta = () => {
  const d = parseInt($("input-reg-dia").value);
  const m = parseInt($("input-reg-mes").value);
  const a = parseInt($("input-reg-ano").value);
  const ori = $("input-reg-ori").value;

  if (isNaN(d) || isNaN(m) || isNaN(a)) {
    $("res-regressiva").textContent = "Preencha a data de destino corretamente.";
    return;
  }

  let anoCalc = (ori === "aq") ? -Math.abs(a) : Math.abs(a);
  const destinoN = anoCalc * 364 + (m - 1) * 28 + (d - 1);
  const hojeN = window.desfocoHoje();
  const diff = destinoN - hojeN;

  if (diff > 0) {
    $("res-regressiva").textContent = `Faltam ${diff} dias para esta data!`;
  } else if (diff < 0) {
    $("res-regressiva").textContent = `Esta data passou há ${Math.abs(diff)} dias.`;
  } else {
    $("res-regressiva").textContent = "Esta data é hoje!";
  }
};

if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js");