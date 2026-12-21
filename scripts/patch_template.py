import re

path = 'scripts/new_template.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add id="nav-eleitos-link" to the navbar link
content = content.replace(
    '<a href="#eleitos" class="px-3 py-1.5 rounded-lg hover:text-white hover:bg-white/[0.04] transition">🏛️ Bancada Eleita</a>',
    '<a href="#eleitos" id="nav-eleitos-link" class="px-3 py-1.5 rounded-lg hover:text-white hover:bg-white/[0.04] transition">🏛️ Bancada Eleita</a>'
)

# 2. Upgrade the #eleitos section HTML
old_section_html = '''  <section id="eleitos" class="max-w-7xl mx-auto px-4 sm:px-6 py-10 w-full border-t border-white/[0.06]">
    <div class="flex flex-wrap items-baseline justify-between gap-2 mb-6">
      <div>
        <span class="text-[11px] font-mono uppercase tracking-wider text-emerald-400 font-bold">// CÂMARA MUNICIPAL DE JUAZEIRO DO NORTE</span>
        <h2 class="font-display font-extrabold text-2xl sm:text-3xl text-white mt-1">Os 21 Vereadores Eleitos (Mandato 2025–2028)</h2>
      </div>
      <p class="text-xs text-slate-400 max-w-md">Lista oficial dos parlamentares eleitos com o quociente eleitoral e votação total apurada em Juazeiro.</p>
    </div>

    <!-- Grid dos 21 Vereadores Eleitos -->
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3.5" id="grid-eleitos-cards">
      <!-- Renderizado via JS -->
    </div>
  </section>'''

new_section_html = '''  <section id="eleitos" class="max-w-7xl mx-auto px-4 sm:px-6 py-10 w-full border-t border-white/[0.06]">
    <div class="flex flex-col md:flex-row md:items-end justify-between gap-4 mb-6">
      <div>
        <div class="flex items-center gap-2 mb-1">
          <span id="bancada-eyebrow" class="text-[11px] font-mono uppercase tracking-wider text-emerald-400 font-bold">// CÂMARA MUNICIPAL DE JUAZEIRO DO NORTE</span>
          <span id="bancada-counter-badge" class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">21 VAGAS</span>
        </div>
        <h2 id="bancada-title" class="font-display font-extrabold text-2xl sm:text-3xl text-white">Os 21 Vereadores Eleitos (Mandato 2025–2028)</h2>
        <p id="bancada-desc" class="text-xs text-slate-400 mt-1 max-w-xl">Lista oficial dos parlamentares municipais eleitos para a Câmara de Juazeiro do Norte com o quociente eleitoral e votação consolidada no município.</p>
      </div>

      <!-- Controles da Bancada: Abas de cargos e seletor de eleitos -->
      <div class="flex flex-wrap items-center gap-2" id="bancada-toolbar">
        <!-- Renderizado dinamicamente via JS -->
      </div>
    </div>

    <!-- Grid dos Cards da Bancada -->
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3.5" id="grid-eleitos-cards">
      <!-- Renderizado via JS -->
    </div>
  </section>'''

if old_section_html in content:
    content = content.replace(old_section_html, new_section_html, 1)
else:
    print("[WARN] old_section_html exact match not found, looking for substring...")
    section_start = content.find('id="eleitos"')
    section_end = content.find('</section>', section_start) + len('</section>')
    content = content[:section_start - len('  <section ')] + new_section_html + content[section_end:]

# 3. Update setAno to call renderBancadaEleita()
old_set_ano = '''      renderBoletim();
      renderMapMarkers();
    }'''
new_set_ano = '''      renderBoletim();
      renderMapMarkers();
      renderBancadaEleita();
    }'''
assert old_set_ano in content, "old_set_ano not found"
content = content.replace(old_set_ano, new_set_ano, 1)

# 4. Replace renderBancadaEleita implementation
old_render_start = content.find('// 9. RENDERIZAR A BANCADA ELEITA')
old_render_end = content.find('// 10. RENDERIZAR OS 5 MACROSETORES')
assert old_render_start != -1 and old_render_end != -1, "Bancada render block boundaries not found"

new_render_code = '''// 9. RENDERIZAR A BANCADA ELEITA (DINÂMICA: 2024 VEREADORES vs 2026 DEPUTADOS/SENADORES)
    let bancadaCargo2026 = 'de'; // 'de', 'df', 'sen'
    let bancadaApenasEleitos = true;

    function setBancadaCargo2026(cargo) {
      bancadaCargo2026 = cargo;
      renderBancadaEleita();
    }

    function toggleBancadaEleitosOnly() {
      bancadaApenasEleitos = !bancadaApenasEleitos;
      renderBancadaEleita();
    }

    function updateBancadaHeader() {
      const eyebrow = document.getElementById('bancada-eyebrow');
      const counterBadge = document.getElementById('bancada-counter-badge');
      const title = document.getElementById('bancada-title');
      const desc = document.getElementById('bancada-desc');
      const navLink = document.getElementById('nav-eleitos-link');

      if (currentAno === 2024) {
        if (navLink) navLink.innerHTML = '🏛️ 21 Vereadores';
        if (eyebrow) {
          eyebrow.textContent = '// CÂMARA MUNICIPAL DE JUAZEIRO DO NORTE';
          eyebrow.className = 'text-[11px] font-mono uppercase tracking-wider text-emerald-400 font-bold';
        }
        if (counterBadge) {
          counterBadge.textContent = '21 VAGAS';
          counterBadge.className = 'px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-emerald-500/15 text-emerald-300 border border-emerald-500/30';
        }
        if (title) title.textContent = 'Os 21 Vereadores Eleitos (Mandato 2025–2028)';
        if (desc) desc.textContent = 'Lista oficial dos parlamentares municipais eleitos para a Câmara de Juazeiro do Norte com o quociente eleitoral e votação apurada no município.';
      } else {
        if (navLink) navLink.innerHTML = '🏛️ Bancada 2026 (Deputados)';
        if (eyebrow) {
          eyebrow.textContent = '// ELEIÇÕES GERAIS 2026 • PODER LEGISLATIVO';
          eyebrow.className = 'text-[11px] font-mono uppercase tracking-wider text-sky-400 font-bold';
        }
        if (counterBadge) {
          if (bancadaCargo2026 === 'de') counterBadge.textContent = '45 VAGAS ALECE';
          else if (bancadaCargo2026 === 'df') counterBadge.textContent = '22 VAGAS BRASÍLIA';
          else counterBadge.textContent = 'SENADO FEDERAL';
          counterBadge.className = 'px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-sky-500/15 text-sky-300 border border-sky-500/30';
        }
        if (title) {
          if (bancadaCargo2026 === 'de') title.textContent = 'Deputados Estaduais (ALECE 2026)';
          else if (bancadaCargo2026 === 'df') title.textContent = 'Deputados Federais do Ceará (2026)';
          else title.textContent = 'Senadores da República (Ceará 2026)';
        }
        if (desc) {
          desc.textContent = 'Apuração dos votos em Juazeiro do Norte para os cargos legislativos de 2026, com identificação de ELEITO e representação no Cariri.';
        }
      }
    }

    function renderBancadaToolbar() {
      const toolbar = document.getElementById('bancada-toolbar');
      if (!toolbar) return;
      toolbar.innerHTML = '';

      if (currentAno === 2024) {
        const btnToggle = document.createElement('button');
        btnToggle.className = bancadaApenasEleitos
          ? 'px-3 py-1.5 rounded-xl text-xs font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-400/40 flex items-center gap-1.5 transition shadow-[0_0_12px_rgba(16,185,129,0.2)]'
          : 'px-3 py-1.5 rounded-xl text-xs font-medium text-slate-400 hover:text-white bg-white/[0.04] border border-white/[0.08] flex items-center gap-1.5 transition';
        btnToggle.innerHTML = bancadaApenasEleitos
          ? '<span>✓</span> <span>Apenas os 21 Eleitos</span>'
          : '<span>Mostrar Todos os Votados</span>';
        btnToggle.onclick = toggleBancadaEleitosOnly;
        toolbar.appendChild(btnToggle);
      } else {
        const cargoGroup = document.createElement('div');
        cargoGroup.className = 'flex items-center gap-1 bg-black/40 p-1 rounded-xl border border-white/[0.08]';

        const cargos = [
          { id: 'de', label: 'Estadual (ALECE)' },
          { id: 'df', label: 'Federal (Brasília)' },
          { id: 'sen', label: 'Senador' }
        ];

        cargos.forEach(c => {
          const btn = document.createElement('button');
          const isSel = bancadaCargo2026 === c.id;
          btn.className = isSel
            ? 'px-3 py-1 rounded-lg text-xs font-bold bg-sky-500/25 text-sky-200 border border-sky-400/40 shadow-[0_0_12px_rgba(56,189,248,0.25)] transition'
            : 'px-3 py-1 rounded-lg text-xs font-medium text-slate-400 hover:text-white hover:bg-white/[0.04] transition';
          btn.textContent = c.label;
          btn.onclick = () => setBancadaCargo2026(c.id);
          cargoGroup.appendChild(btn);
        });

        toolbar.appendChild(cargoGroup);

        const btnToggle = document.createElement('button');
        btnToggle.className = bancadaApenasEleitos
          ? 'px-3 py-1.5 rounded-xl text-xs font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-400/40 flex items-center gap-1.5 transition shadow-[0_0_12px_rgba(16,185,129,0.2)]'
          : 'px-3 py-1.5 rounded-xl text-xs font-medium text-slate-400 hover:text-white bg-white/[0.04] border border-white/[0.08] flex items-center gap-1.5 transition';
        btnToggle.innerHTML = bancadaApenasEleitos
          ? '<span>✓</span> <span>Apenas Eleitos</span>'
          : '<span>Mais Votados em Juazeiro</span>';
        btnToggle.onclick = toggleBancadaEleitosOnly;
        toolbar.appendChild(btnToggle);
      }
    }

    function renderBancadaEleita() {
      updateBancadaHeader();
      renderBancadaToolbar();

      const container = document.getElementById('grid-eleitos-cards');
      if (!container) return;
      container.innerHTML = '';

      let list = [];
      let electedSet = [];
      let cargoTag = '';

      if (currentAno === 2024) {
        electedSet = DATA.eleitos_ver || [];
        const raw = DATA.geral_2024.ver || [];
        list = bancadaApenasEleitos
          ? raw.filter(c => electedSet.includes(c[0]))
          : raw.slice(0, 42);
        cargoTag = 'Vereador';
      } else {
        if (bancadaCargo2026 === 'de') {
          electedSet = DATA.eleitos_de || [];
          const raw = DATA.geral_2026.de || [];
          list = bancadaApenasEleitos
            ? raw.filter(c => electedSet.includes(c[0]))
            : raw.slice(0, 45);
          cargoTag = 'Dep. Estadual (ALECE)';
        } else if (bancadaCargo2026 === 'df') {
          electedSet = DATA.eleitos_df || [];
          const raw = DATA.geral_2026.df || [];
          list = bancadaApenasEleitos
            ? raw.filter(c => electedSet.includes(c[0]))
            : raw.slice(0, 30);
          cargoTag = 'Dep. Federal';
        } else {
          electedSet = DATA.eleitos_sen || [400];
          const raw = DATA.geral_2026.sen || [];
          list = bancadaApenasEleitos
            ? raw.filter(c => electedSet.includes(c[0]))
            : raw.slice(0, 10);
          cargoTag = 'Senador';
        }
      }

      if (list.length === 0) {
        container.innerHTML = `
          <div class="col-span-full p-8 text-center glass-card border border-white/[0.08] text-slate-400">
            Nenhum candidato localizado com o filtro selecionado.
          </div>
        `;
        return;
      }

      list.forEach((cand, idx) => {
        const [num, nome, votos] = cand;
        const isElected = electedSet.includes(num);
        const cor = getCandidateColor(num);

        const card = document.createElement('div');
        card.className = isElected
          ? "glass-card p-3.5 flex items-center justify-between gap-3 border border-emerald-500/25 hover:border-emerald-400/50 bg-gradient-to-r from-emerald-950/20 via-slate-900/40 to-slate-950/60 transition group card-light-bar"
          : "glass-card p-3.5 flex items-center justify-between gap-3 border border-white/[0.06] hover:border-white/[0.18] bg-slate-900/40 transition group";

        const badgeHtml = isElected
          ? `<span class="inline-flex items-center gap-1 text-[10px] font-mono font-bold text-emerald-400 bg-emerald-500/10 px-1.5 py-0.5 rounded border border-emerald-500/30">
               <span class="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span> ELEITO &bull; ${cargoTag}
             </span>`
          : `<span class="inline-flex items-center gap-1 text-[10px] font-mono font-semibold text-slate-400 bg-white/[0.04] px-1.5 py-0.5 rounded border border-white/[0.08]">
               <span class="w-1.5 h-1.5 rounded-full bg-slate-500"></span> NÃO ELEITO &bull; ${cargoTag}
             </span>`;

        card.innerHTML = `
          <div class="flex items-center gap-3 truncate">
            <span class="font-mono text-slate-500 text-xs font-bold w-6 text-right">#${idx + 1}</span>
            <div class="w-9 h-9 rounded-xl flex items-center justify-center font-mono font-bold text-white text-xs shrink-0 shadow-md" style="background: ${cor}">
              ${num}
            </div>
            <div class="truncate">
              <div class="font-display font-bold text-white text-xs truncate group-hover:text-emerald-300 transition" title="${nome}">${nome}</div>
              <div class="text-[10px] text-slate-400 flex items-center gap-1.5 mt-0.5">
                ${badgeHtml}
              </div>
            </div>
          </div>
          <div class="text-right font-mono shrink-0">
            <div class="text-xs font-extrabold ${isElected ? 'text-emerald-300' : 'text-slate-200'}">${votos.toLocaleString('pt-BR')}</div>
            <div class="text-[9px] text-slate-500 uppercase tracking-wider">votos apurados</div>
          </div>
        `;
        container.appendChild(card);
      });
    }

    '''

content = content[:old_render_start] + new_render_code + content[old_render_end:]

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

print("[OK] scripts/new_template.py patched successfully!")
