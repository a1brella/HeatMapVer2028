# -*- coding: utf-8 -*-
"""
Compilador do Portal Estadual do Ceará (outputs/ce/index.html)
Apresenta Inteligência Eleitoral em 2 Níveis:
1. NÍVEL MACRO ESTADUAL: Ceará Inteiro (6.9M eleitores, 184 municípios no mapa, 184 prefeituras por partido, Geral 2026)
2. NÍVEL MICRO MUNICIPAL: Qualquer um dos 184 municípios com colégios, bairros e vereadores eleitos
"""
import os
import json

OUTPUT_HTML = "outputs/ce/index.html"
CATALOG_PATH = "outputs/ce/catalog.json"
MACRO_PATH = "outputs/ce/data/ceara_macro.json"
DEFAULT_CITY_PATH = "outputs/ce/data/14478.json" # Juazeiro do Norte

def build_portal():
    print("[*] Carregando catálogo, macro estadual e cidade padrão...")
    with open(CATALOG_PATH, 'r', encoding='utf-8') as f:
        catalog_json = f.read()

    with open(MACRO_PATH, 'r', encoding='utf-8') as f:
        macro_json = f.read()

    with open(DEFAULT_CITY_PATH, 'r', encoding='utf-8') as f:
        default_city_json = f.read()

    # Leaflet
    with open("data/leaflet.min.css", 'r', encoding='utf-8') as f:
        leaflet_css = f.read()
    with open("data/leaflet.min.js", 'r', encoding='utf-8') as f:
        leaflet_js = f.read()

    html_template = f"""<!DOCTYPE html>
<html lang="pt-BR" class="dark scroll-smooth">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Ceará 184 &bull; Inteligência Eleitoral do Estado Inteiro e dos 184 Municípios</title>
  
  <!-- FONTES: Space Grotesk, Plus Jakarta Sans, JetBrains Mono -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Space+Grotesk:wght@500;600;700;800&display=swap" rel="stylesheet">
  
  <!-- Tailwind CSS -->
  <script src="https://cdn.tailwindcss.com"></script>
  <script>
    tailwind.config = {{
      darkMode: 'class',
      theme: {{
        extend: {{
          colors: {{
            brand: {{
              50: '#f0f9ff',
              400: '#38bdf8',
              500: '#0ea5e9',
              600: '#0284c7',
            }}
          }}
        }}
      }}
    }}
  </script>

  <style>
    {leaflet_css}

    :root {{
      --bg-void: #030712;
      --surface-glass: rgba(15, 23, 42, 0.78);
      --surface-card: rgba(17, 24, 39, 0.85);
      --border-subtle: rgba(255, 255, 255, 0.08);
      --border-glow: rgba(56, 189, 248, 0.25);
    }}

    body {{
      font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
      background-color: var(--bg-void);
      color: #f3f4f6;
      min-height: 100vh;
      background-image: 
        radial-gradient(circle at 15% 0%, rgba(56, 189, 248, 0.12) 0%, transparent 40%),
        radial-gradient(circle at 85% 10%, rgba(16, 185, 129, 0.10) 0%, transparent 45%),
        radial-gradient(rgba(255, 255, 255, 0.03) 1px, transparent 1px);
      background-size: 100% 100%, 100% 100%, 24px 24px;
      background-attachment: fixed;
    }}

    .font-display {{ font-family: 'Space Grotesk', sans-serif; }}
    .font-mono {{ font-family: 'JetBrains Mono', monospace; font-variant-numeric: tabular-nums; }}

    .glass-nav {{
      background: rgba(10, 15, 29, 0.90);
      backdrop-filter: blur(20px);
      -webkit-backdrop-filter: blur(20px);
      border-bottom: 1px solid var(--border-subtle);
    }}

    .glass-card {{
      background: var(--surface-card);
      backdrop-filter: blur(16px);
      -webkit-backdrop-filter: blur(16px);
      border: 1px solid var(--border-subtle);
      transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
    }}

    .glass-card:hover {{
      border-color: rgba(255, 255, 255, 0.18);
    }}

    #ceara-map {{
      height: 100%;
      min-height: 520px;
      width: 100%;
      border-radius: 1rem;
      background: #090d16;
    }}

    .leaflet-container {{
      background: #090d16 !important;
      font-family: inherit;
    }}

    .leaflet-popup-content-wrapper {{
      background: rgba(15, 23, 42, 0.95) !important;
      color: #f3f4f6 !important;
      border: 1px solid rgba(255, 255, 255, 0.12) !important;
      backdrop-filter: blur(12px) !important;
      border-radius: 0.75rem !important;
      box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.7) !important;
    }}
    .leaflet-popup-tip {{
      background: rgba(15, 23, 42, 0.95) !important;
    }}

    ::-webkit-scrollbar {{ width: 6px; height: 6px; }}
    ::-webkit-scrollbar-track {{ background: rgba(0, 0, 0, 0.2); }}
    ::-webkit-scrollbar-thumb {{ background: rgba(255, 255, 255, 0.15); border-radius: 3px; }}
    ::-webkit-scrollbar-thumb:hover {{ background: rgba(56, 189, 248, 0.4); }}
  </style>
</head>
<body class="antialiased flex flex-col min-h-screen">

  <!-- TOP COMMAND BAR -->
  <header class="glass-nav sticky top-0 z-50 py-3 px-4 lg:px-8">
    <div class="max-w-7xl mx-auto flex flex-col lg:flex-row items-center justify-between gap-3">
      
      <!-- LOGO / IDENTIFICADOR -->
      <div class="flex items-center gap-3 w-full lg:w-auto justify-between">
        <div class="flex items-center gap-3">
          <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-sky-500 via-emerald-400 to-amber-300 p-0.5 flex items-center justify-center shadow-lg shadow-sky-500/20 cursor-pointer" onclick="selectStateView()">
            <div class="w-full h-full bg-slate-950 rounded-[10px] flex items-center justify-center">
              <span class="font-display font-black text-sky-400 text-lg tracking-tighter">CE</span>
            </div>
          </div>
          <div>
            <div class="flex items-center gap-2">
              <h1 class="font-display font-extrabold text-white text-base lg:text-lg tracking-tight">CEARÁ 184</h1>
              <span class="text-[10px] font-mono font-bold tracking-widest px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">ESTADO INTEIRO</span>
            </div>
            <p class="text-[11px] text-slate-400">Inteligência Eleitoral &bull; 6.9M de Eleitores &bull; 184 Municípios</p>
          </div>
        </div>

        <!-- MODO ANO TOGGLE (MOBILE ONLY) -->
        <div class="lg:hidden flex items-center gap-1 bg-slate-900/90 p-1 rounded-xl border border-white/10 text-xs">
          <button id="toggle-ano-2024-m" class="px-2.5 py-1 rounded-lg font-bold transition-all bg-sky-500 text-slate-950" onclick="setAno('2024')">2024</button>
          <button id="toggle-ano-2026-m" class="px-2.5 py-1 rounded-lg font-bold text-slate-400 transition-all hover:text-white" onclick="setAno('2026')">2026</button>
        </div>
      </div>

      <!-- AUTOCOMPLETE SEARCH BOX (184 MUNICÍPIOS) -->
      <div class="relative w-full max-w-md">
        <div class="relative flex items-center">
          <div class="absolute left-3.5 text-slate-400 pointer-events-none">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"></path></svg>
          </div>
          <input 
            type="text" 
            id="city-search" 
            placeholder="Buscar qualquer município do Ceará (ex: Juazeiro, Fortaleza, Sobral, Crato...)" 
            autocomplete="off"
            class="w-full bg-slate-900/90 text-sm text-white placeholder-slate-400 pl-10 pr-10 py-2 rounded-xl border border-white/10 focus:outline-none focus:border-sky-400 focus:ring-1 focus:ring-sky-400 transition-all font-medium"
            oninput="handleSearchInput(this.value)"
            onfocus="showDropdown()"
          />
          <button id="clear-search" onclick="clearSearch()" class="hidden absolute right-3 text-slate-400 hover:text-white text-xs">✕</button>
        </div>

        <!-- DROPDOWN SEARCH RESULTS -->
        <div id="city-dropdown" class="hidden absolute left-0 right-0 mt-2 max-h-80 overflow-y-auto bg-slate-900/95 backdrop-blur-xl border border-white/15 rounded-xl shadow-2xl z-50 divide-y divide-white/5">
        </div>
      </div>

      <!-- VISÃO TOGGLE & ANO (DESKTOP) -->
      <div class="hidden lg:flex items-center gap-3">
        <!-- TOGGLE ESTADO / CIDADES -->
        <div class="flex items-center gap-1 bg-slate-900/90 p-1 rounded-xl border border-white/10 text-xs">
          <button id="toggle-view-state" class="px-3 py-1.5 rounded-lg font-bold transition-all bg-emerald-500 text-slate-950 shadow-md shadow-emerald-500/20" onclick="selectStateView()">
            🌐 Estado Inteiro
          </button>
          <button id="toggle-view-city" class="px-3 py-1.5 rounded-lg font-bold text-slate-400 transition-all hover:text-white" onclick="selectCity('14478')">
            📍 Por Cidade
          </button>
        </div>

        <!-- TOGGLE 2024 / 2026 -->
        <div class="flex items-center gap-1 bg-slate-900/90 p-1 rounded-xl border border-white/10 text-xs">
          <button id="toggle-ano-2024" class="px-3 py-1.5 rounded-lg font-bold transition-all bg-sky-500 text-slate-950 shadow-md shadow-sky-500/20" onclick="setAno('2024')">2024 Municipal</button>
          <button id="toggle-ano-2026" class="px-3 py-1.5 rounded-lg font-bold text-slate-400 transition-all hover:text-white" onclick="setAno('2026')">BR 2026 Geral</button>
        </div>
      </div>

    </div>

    <!-- QUICK ATALHOS BAR -->
    <div class="max-w-7xl mx-auto mt-2.5 pt-2 border-t border-white/5 flex items-center gap-1.5 overflow-x-auto text-[11px] font-medium no-scrollbar">
      <span class="text-slate-400 font-bold uppercase tracking-wider text-[10px] mr-1 shrink-0">Navegação:</span>
      <button onclick="selectStateView()" id="pill-ceara-state" class="city-pill px-3 py-1 rounded-lg bg-emerald-500/20 border border-emerald-500/40 text-emerald-300 font-bold hover:bg-emerald-500/30 transition-all shrink-0 flex items-center gap-1">
        <span>🌐 Ceará (Estado Inteiro)</span>
      </button>
      <button onclick="selectCity('14478')" class="city-pill px-2.5 py-1 rounded-lg bg-slate-800/80 border border-white/10 text-slate-300 hover:bg-slate-700 transition-all shrink-0" data-cd="14478">Juazeiro do Norte</button>
      <button onclick="selectCity('13897')" class="city-pill px-2.5 py-1 rounded-lg bg-slate-800/80 border border-white/10 text-slate-300 hover:bg-slate-700 transition-all shrink-0" data-cd="13897">Fortaleza</button>
      <button onclick="selectCity('13730')" class="city-pill px-2.5 py-1 rounded-lg bg-slate-800/80 border border-white/10 text-slate-300 hover:bg-slate-700 transition-all shrink-0" data-cd="13730">Caucaia</button>
      <button onclick="selectCity('15857')" class="city-pill px-2.5 py-1 rounded-lg bg-slate-800/80 border border-white/10 text-slate-300 hover:bg-slate-700 transition-all shrink-0" data-cd="15857">Maracanaú</button>
      <button onclick="selectCity('15598')" class="city-pill px-2.5 py-1 rounded-lg bg-slate-800/80 border border-white/10 text-slate-300 hover:bg-slate-700 transition-all shrink-0" data-cd="15598">Sobral</button>
      <button onclick="selectCity('13854')" class="city-pill px-2.5 py-1 rounded-lg bg-slate-800/80 border border-white/10 text-slate-300 hover:bg-slate-700 transition-all shrink-0" data-cd="13854">Crato</button>
      <button onclick="selectCity('14290')" class="city-pill px-2.5 py-1 rounded-lg bg-slate-800/80 border border-white/10 text-slate-300 hover:bg-slate-700 transition-all shrink-0" data-cd="14290">Itapipoca</button>
      <button onclick="selectCity('14117')" class="city-pill px-2.5 py-1 rounded-lg bg-slate-800/80 border border-white/10 text-slate-300 hover:bg-slate-700 transition-all shrink-0" data-cd="14117">Iguatu</button>
      <button onclick="selectCity('15350')" class="city-pill px-2.5 py-1 rounded-lg bg-slate-800/80 border border-white/10 text-slate-300 hover:bg-slate-700 transition-all shrink-0" data-cd="15350">Quixadá</button>
      <button onclick="selectCity('13498')" class="city-pill px-2.5 py-1 rounded-lg bg-slate-800/80 border border-white/10 text-slate-300 hover:bg-slate-700 transition-all shrink-0" data-cd="13498">Brejo Santo</button>
    </div>
  </header>

  <!-- CORPO PRINCIPAL -->
  <main class="max-w-7xl mx-auto w-full px-4 lg:px-8 py-5 flex-1 flex flex-col gap-5">

    <!-- HUD TELEMETRIA (4 CARDS) -->
    <div class="grid grid-cols-2 lg:grid-cols-4 gap-3 lg:gap-4">
      
      <!-- CARD 1: ELEITORADO -->
      <div class="glass-card p-4 rounded-2xl relative overflow-hidden group">
        <div class="absolute -right-4 -bottom-4 w-20 h-20 bg-sky-500/10 rounded-full blur-xl group-hover:bg-sky-500/20 transition-all"></div>
        <div class="text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-1 flex items-center justify-between">
          <span id="title-eleitores">Eleitorado Total</span>
          <span class="w-2 h-2 rounded-full bg-sky-400 animate-pulse"></span>
        </div>
        <div id="stat-eleitores" class="font-display font-extrabold text-2xl lg:text-3xl text-white tracking-tight font-mono">---</div>
        <div id="stat-muni-nome" class="text-xs text-sky-400 font-medium mt-1 truncate">Carregando dados...</div>
      </div>

      <!-- CARD 2: MUNICÍPIOS OU LOCAIS -->
      <div class="glass-card p-4 rounded-2xl relative overflow-hidden group">
        <div class="absolute -right-4 -bottom-4 w-20 h-20 bg-emerald-500/10 rounded-full blur-xl group-hover:bg-emerald-500/20 transition-all"></div>
        <div class="text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-1 flex items-center justify-between">
          <span id="title-stat-2">Municípios</span>
          <span class="text-emerald-400 text-xs">100%</span>
        </div>
        <div id="stat-locais" class="font-display font-extrabold text-2xl lg:text-3xl text-emerald-400 tracking-tight font-mono">---</div>
        <div id="desc-stat-2" class="text-xs text-slate-400 font-medium mt-1">Cidades georreferenciadas</div>
      </div>

      <!-- CARD 3: SEÇÕES -->
      <div class="glass-card p-4 rounded-2xl relative overflow-hidden group">
        <div class="absolute -right-4 -bottom-4 w-20 h-20 bg-purple-500/10 rounded-full blur-xl group-hover:bg-purple-500/20 transition-all"></div>
        <div class="text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-1 flex items-center justify-between">
          <span>Seções Eleitorais</span>
          <span class="text-purple-400 text-xs">Oficial</span>
        </div>
        <div id="stat-secoes" class="font-display font-extrabold text-2xl lg:text-3xl text-purple-300 tracking-tight font-mono">---</div>
        <div class="text-xs text-slate-400 font-medium mt-1">Urnas eletrônicas apuradas</div>
      </div>

      <!-- CARD 4: LIDERANÇA OU PREFEITO -->
      <div class="glass-card p-4 rounded-2xl relative overflow-hidden group border-amber-500/20 bg-gradient-to-br from-slate-900/90 to-amber-950/20">
        <div class="absolute -right-4 -bottom-4 w-20 h-20 bg-amber-500/10 rounded-full blur-xl group-hover:bg-amber-500/20 transition-all"></div>
        <div class="text-[11px] font-bold uppercase tracking-wider text-amber-400 mb-1 flex items-center justify-between">
          <span id="title-stat-4">Prefeituras / Liderança</span>
          <span class="text-amber-400 text-xs">★ Resultado</span>
        </div>
        <div id="stat-prefeito-nome" class="font-display font-bold text-sm lg:text-base text-white tracking-tight truncate">---</div>
        <div id="stat-prefeito-votos" class="text-xs text-amber-300 font-mono font-semibold mt-1">---</div>
      </div>

    </div>

    <!-- ÁREA DE COMANDO: SPLIT MAPA + PAINEL DE INTELIGÊNCIA -->
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-5 flex-1">
      
      <!-- COLUNA ESQUERDA: MAPA TÁTICO GEOESPACIAL (7 COLS) -->
      <div class="lg:col-span-7 flex flex-col gap-3">
        <div class="glass-card p-3 rounded-2xl flex-1 flex flex-col relative min-h-[520px] lg:min-h-[640px]">
          
          <!-- MAP CONTROLS DOCK -->
          <div class="absolute top-6 left-6 right-6 z-[400] flex items-center justify-between pointer-events-none">
            <div class="glass-card px-3 py-1.5 rounded-xl border border-white/10 pointer-events-auto flex items-center gap-2 shadow-lg">
              <span id="map-status-dot" class="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse"></span>
              <span id="map-active-target" class="text-xs font-bold text-white">Todos os 184 Municípios do Ceará</span>
            </div>
            
            <div class="flex items-center gap-2 pointer-events-auto">
              <button onclick="resetMapView()" class="glass-card px-2.5 py-1.5 rounded-xl border border-white/10 text-xs text-slate-300 hover:text-white hover:border-sky-400 transition-all flex items-center gap-1 shadow-lg" title="Centralizar Mapa">
                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 8V4m0 0h4M4 4l5 5m11-1V4m0 0h-4m4 0l-5 5M4 16v4m0 0h4m-4 0l5-5m11 5l-5-5m5 5v-4m0 4h-4"></path></svg>
                <span>Recentralizar</span>
              </button>
              <button onclick="selectStateView()" id="btn-back-state" class="hidden glass-card px-2.5 py-1.5 rounded-xl border border-emerald-500/40 bg-emerald-950/30 text-xs text-emerald-300 hover:bg-emerald-900/40 transition-all flex items-center gap-1 shadow-lg">
                <span>⬅ Visão Estadual</span>
              </button>
              <button onclick="clearCandidateFilter()" id="btn-clear-filter" class="hidden glass-card px-2.5 py-1.5 rounded-xl border border-red-500/30 text-xs text-red-300 hover:bg-red-500/20 transition-all flex items-center gap-1 shadow-lg">
                <span>Limpar Filtro</span>
              </button>
            </div>
          </div>

          <!-- MAP CONTAINER -->
          <div id="ceara-map" class="flex-1 w-full h-full"></div>
          
          <!-- MAP LEGENDA -->
          <div class="mt-2.5 px-2 flex items-center justify-between text-[11px] text-slate-400">
            <div id="map-legend-items" class="flex items-center gap-3">
              <span class="flex items-center gap-1"><span class="w-2.5 h-2.5 rounded-full bg-amber-400 inline-block"></span> PSB</span>
              <span class="flex items-center gap-1"><span class="w-2.5 h-2.5 rounded-full bg-red-500 inline-block"></span> PT</span>
              <span class="flex items-center gap-1"><span class="w-2.5 h-2.5 rounded-full bg-blue-500 inline-block"></span> PSD</span>
              <span class="flex items-center gap-1"><span class="w-2.5 h-2.5 rounded-full bg-emerald-500 inline-block"></span> Republicanos</span>
              <span class="flex items-center gap-1"><span class="w-2.5 h-2.5 rounded-full bg-cyan-400 inline-block"></span> União</span>
            </div>
            <span id="map-hint-text">Clique em qualquer cidade no mapa para mergulhar</span>
          </div>

        </div>
      </div>

      <!-- COLUNA DIREITA: CONSOLE DE INTELIGÊNCIA & ABAS (5 COLS) -->
      <div class="lg:col-span-5 flex flex-col gap-3">
        <div class="glass-card p-4 rounded-2xl flex-1 flex flex-col min-h-[520px]">
          
          <!-- TAB HEADER BUTTONS -->
          <div class="flex items-center gap-1 border-b border-white/10 pb-3 mb-3 overflow-x-auto no-scrollbar text-xs">
            <button id="tab-pref" onclick="switchTab('pref')" class="tab-btn px-3 py-1.5 rounded-xl font-bold transition-all bg-sky-500/20 text-sky-300 border border-sky-500/30">
              <span id="tab-pref-label">Prefeituras & Partidos</span>
            </button>
            <button id="tab-ver" onclick="switchTab('ver')" class="tab-btn px-3 py-1.5 rounded-xl font-semibold text-slate-400 hover:text-white transition-all">
              <span id="tab-ver-label">Maiores Cidades</span>
            </button>
            <button id="tab-bairros" onclick="switchTab('bairros')" class="tab-btn px-3 py-1.5 rounded-xl font-semibold text-slate-400 hover:text-white transition-all">
              <span id="tab-bairros-label">Regiões / Bairros</span>
            </button>
            <button id="tab-2026" onclick="switchTab('2026')" class="tab-btn px-3 py-1.5 rounded-xl font-semibold text-slate-400 hover:text-white transition-all">Geral 2026</button>
          </div>

          <!-- TAB CONTENT CONTAINERS -->
          <div class="flex-1 overflow-y-auto max-h-[560px] pr-1">
            
            <!-- ABA 1: PREFEITO / PARTIDOS -->
            <div id="pane-pref" class="tab-pane flex flex-col gap-2.5">
              <div class="text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-1 flex items-center justify-between">
                <span id="pane-pref-title">Mapa Político das 184 Prefeituras (2024)</span>
                <span class="text-sky-400 text-[10px]">Dados Consolidados</span>
              </div>
              <div id="pref-list" class="flex flex-col gap-2">
              </div>
            </div>

            <!-- ABA 2: VEREADORES / MAIORES CIDADES -->
            <div id="pane-ver" class="tab-pane hidden flex flex-col gap-2.5">
              <div class="flex items-center justify-between mb-1">
                <span id="pane-ver-title" class="text-[11px] font-bold uppercase tracking-wider text-slate-400">Ranking Estadual de Colégios</span>
                <span id="ver-count-badge" class="text-[11px] font-mono text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded-full border border-emerald-500/20">184 Cidades</span>
              </div>
              
              <div id="ver-filter-box" class="flex items-center gap-1.5 text-xs mb-2">
                <button onclick="filterVereadores('eleitos')" id="filter-ver-eleitos" class="px-2.5 py-1 rounded-lg bg-emerald-500/20 text-emerald-300 font-bold border border-emerald-500/30">Eleitos</button>
                <button onclick="filterVereadores('todos')" id="filter-ver-todos" class="px-2.5 py-1 rounded-lg bg-slate-800 text-slate-400 hover:text-white font-medium">Todos</button>
              </div>

              <div id="ver-list" class="flex flex-col gap-2">
              </div>
            </div>

            <!-- ABA 3: BAIRROS / REGIÕES -->
            <div id="pane-bairros" class="tab-pane hidden flex flex-col gap-2.5">
              <div id="pane-bairros-title" class="text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-1">
                Distribuição Territorial e Macrorregiões do Ceará
              </div>
              <div id="bairros-list" class="flex flex-col gap-2">
              </div>
            </div>

            <!-- ABA 4: ELEIÇÕES GERAIS 2026 -->
            <div id="pane-2026" class="tab-pane hidden flex flex-col gap-3">
              <div id="pane-2026-title" class="text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-1">
                Desempenho no Estado do Ceará &bull; Eleições Gerais
              </div>
              
              <!-- SUB-ABAS 2026 -->
              <div class="flex items-center gap-1.5 text-xs">
                <button onclick="setSubCargo2026('gov')" id="sub-gov" class="px-2.5 py-1 rounded-lg bg-sky-500/20 text-sky-300 font-bold border border-sky-500/30">Governador</button>
                <button onclick="setSubCargo2026('sen')" id="sub-sen" class="px-2.5 py-1 rounded-lg bg-slate-800 text-slate-400 hover:text-white font-medium">Senador</button>
                <button onclick="setSubCargo2026('depfed')" id="sub-depfed" class="px-2.5 py-1 rounded-lg bg-slate-800 text-slate-400 hover:text-white font-medium">Dep. Federal</button>
                <button onclick="setSubCargo2026('depest')" id="sub-depest" class="px-2.5 py-1 rounded-lg bg-slate-800 text-slate-400 hover:text-white font-medium">Dep. Estadual</button>
              </div>

              <div id="geral-list" class="flex flex-col gap-2">
              </div>
            </div>

          </div>

        </div>
      </div>

    </div>

  </main>

  <!-- FOOTER -->
  <footer class="glass-nav py-4 px-4 text-center text-xs text-slate-400 mt-auto border-t border-white/5">
    <div class="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-2">
      <p>Inteligência Eleitoral &bull; Base Consolidada dos 184 Municípios do Ceará &bull; Dados Abertos TSE</p>
      <p class="font-mono text-[11px] text-slate-400">Processado via DuckDB &bull; Host: nordic-claw</p>
    </div>
  </footer>

  <!-- LEAFLET JS SCRIPT -->
  <script>{leaflet_js}</script>

  <!-- DADOS INICIAIS EMBUTIDOS -->
  <script>
    const CATALOG = {catalog_json};
    const MACRO_DATA = {macro_json};
    let CURRENT_CITY = null;
    let VIEW_MODE = 'STATE'; // 'STATE' ou 'CITY'

    const CITY_CACHE = {{
      "{DEFAULT_CITY_PATH.split('/')[-1].replace('.json', '')}": {default_city_json}
    }};

    const CARTO_KEY = "cb1_4ujj_1_c9621ddb0ec90c4fddd3ff22";
    let map = null;
    let markersLayer = null;
    let activeCandidateFilter = null;
    let currentAno = '2024';
    let currentTab = 'pref';
    let currentSub2026 = 'gov';
    let vereadorFilterMode = 'eleitos';

    // Inicialização do Mapa
    function initMap() {{
      map = L.map('ceara-map', {{
        zoomControl: true,
        attributionControl: false
      }}).setView(MACRO_DATA.info.center, MACRO_DATA.info.zoom);

      // Dark CARTO Tiles Oficial com API Key (5M req/mês)
      L.tileLayer('https://{{s}}.basemaps.cartocdn.com/rastertiles/dark_all/{{z}}/{{x}}/{{y}}.png?key=' + CARTO_KEY, {{
        maxZoom: 19,
        subdomains: 'abcd',
        attribution: '&copy; CARTO &copy; OpenStreetMap'
      }}).addTo(map);

      markersLayer = L.layerGroup().addTo(map);
      renderMap();
    }}

    // Renderiza Mapa de acordo com o modo atual (ESTADO ou CIDADE)
    function renderMap() {{
      if (!markersLayer) return;
      markersLayer.clearLayers();

      if (VIEW_MODE === 'STATE') {{
        renderStateMap();
      }} else {{
        renderCityMap();
      }}
    }}

    // Renderiza Todos os 184 Municípios no Mapa do Ceará
    function renderStateMap() {{
      const municipios = MACRO_DATA.municipios || CATALOG || [];
      const partyFilter = activeCandidateFilter;

      municipios.forEach(m => {{
        if (!m.center || m.center[0] == null) return;
        const pref = m.prefeito_eleito || {{}};
        const matchParty = !partyFilter || pref.partido === partyFilter;

        const eleit = m.eleitores || 0;
        let radius = 5 + Math.round(Math.sqrt(eleit) / 75);
        if (radius > 26) radius = 26;
        if (radius < 5) radius = 5;

        const cor = m.cor || '#38bdf8';
        const opacity = matchParty ? 0.85 : 0.2;
        const fillOpacity = matchParty ? 0.70 : 0.1;

        const marker = L.circleMarker(m.center, {{
          radius: radius,
          color: matchParty ? cor : '#475569',
          weight: 2,
          fillColor: cor,
          fillOpacity: fillOpacity
        }});

        const popupContent = `
          <div class="p-2 space-y-1.5 font-sans min-w-[200px]">
            <div class="flex items-center justify-between border-b border-white/10 pb-1">
              <span class="font-extrabold text-sm text-white">${{m.nome}}</span>
              <span class="text-[10px] font-mono px-1.5 py-0.5 rounded bg-sky-500/20 text-sky-300 font-bold">${{pref.partido || '---'}}</span>
            </div>
            <div class="text-xs text-amber-300 font-medium">Prefeito: ${{pref.nome ? pref.nome.split(' (')[0] : '---'}}</div>
            <div class="flex items-center justify-between text-xs font-mono text-slate-300">
              <span>Eleitorado:</span>
              <span class="font-bold text-white">${{eleit.toLocaleString('pt-BR')}}</span>
            </div>
            <div class="flex items-center justify-between text-xs font-mono text-slate-400">
              <span>Locais / Seções:</span>
              <span>${{m.locais}} / ${{m.secoes}}</span>
            </div>
            <button onclick="selectCity('${{m.cd}}')" class="w-full mt-2 py-1.5 px-3 rounded-lg bg-sky-500 hover:bg-sky-400 text-slate-950 font-bold text-xs transition-all shadow-md">
              🔍 Explorar Cidade
            </button>
          </div>
        `;

        marker.bindPopup(popupContent);
        markersLayer.addLayer(marker);
      }});
    }}

    // Renderiza Colégios Eleitorais da Cidade Selecionada
    function renderCityMap() {{
      const locais = CURRENT_CITY.locais || [];
      const candFilter = activeCandidateFilter;
      const votesMap = candFilter ? (candFilter.votos_por_local || {{}}) : null;

      let maxVotos = 1;
      if (candFilter && votesMap) {{
        for (const k in votesMap) {{
          if (votesMap[k] > maxVotos) maxVotos = votesMap[k];
        }}
      }}

      locais.forEach(loc => {{
        const hasVotes = votesMap && votesMap[loc.id] !== undefined;
        const candVotes = hasVotes ? votesMap[loc.id] : 0;
        
        let radius = 6;
        let color = '#38bdf8';
        let fillColor = '#0284c7';
        let fillOpacity = 0.65;

        if (candFilter) {{
          if (candVotes > 0) {{
            const ratio = candVotes / maxVotos;
            radius = 6 + Math.round(ratio * 16);
            color = ratio > 0.5 ? '#10b981' : '#38bdf8';
            fillColor = ratio > 0.5 ? '#059669' : '#0284c7';
            fillOpacity = 0.85;
          }} else {{
            radius = 3;
            color = '#64748b';
            fillColor = '#334155';
            fillOpacity = 0.3;
          }}
        }}

        const marker = L.circleMarker([loc.lat, loc.lon], {{
          radius: radius,
          color: color,
          weight: 2,
          fillColor: fillColor,
          fillOpacity: fillOpacity
        }});

        let popupContent = `
          <div class="p-2 space-y-1 font-sans">
            <div class="font-bold text-sm text-white">${{loc.nome}}</div>
            <div class="text-xs text-sky-400 font-medium">${{loc.bairro}}</div>
            <div class="text-[11px] text-slate-400">${{loc.endereco || 'Endereço não cadastrado'}}</div>
            <div class="pt-2 border-t border-white/10 flex items-center justify-between text-xs font-mono">
              <span class="text-slate-400">Eleitores Aptos:</span>
              <span class="font-bold text-white">${{loc.eleitores.toLocaleString('pt-BR')}}</span>
            </div>
            <div class="flex items-center justify-between text-xs font-mono">
              <span class="text-slate-400">Seções:</span>
              <span class="font-bold text-slate-300">${{loc.secoes}}</span>
            </div>
        `;

        if (candFilter) {{
          const pctLocal = loc.eleitores > 0 ? ((candVotes / loc.eleitores) * 100).toFixed(1) : 0;
          popupContent += `
            <div class="pt-2 border-t border-white/10 space-y-1">
              <div class="text-[11px] font-bold text-emerald-400">${{candFilter.nome}}</div>
              <div class="flex items-center justify-between text-xs font-mono font-bold">
                <span class="text-slate-300">Votos no Colégio:</span>
                <span class="text-emerald-300">${{candVotes.toLocaleString('pt-BR')}} (${{pctLocal}}%)</span>
              </div>
            </div>
          `;
        }}

        popupContent += `</div>`;
        marker.bindPopup(popupContent);
        markersLayer.addLayer(marker);
      }});
    }}

    function resetMapView() {{
      if (!map) return;
      if (VIEW_MODE === 'STATE') {{
        map.flyTo(MACRO_DATA.info.center, MACRO_DATA.info.zoom, {{ duration: 1.2 }});
      }} else if (CURRENT_CITY && CURRENT_CITY.info.center) {{
        map.flyTo(CURRENT_CITY.info.center, 12, {{ duration: 1.2 }});
      }}
    }}

    function clearCandidateFilter() {{
      activeCandidateFilter = null;
      document.getElementById('btn-clear-filter').classList.add('hidden');
      if (VIEW_MODE === 'STATE') {{
        document.getElementById('map-active-target').textContent = 'Todos os 184 Municípios do Ceará';
      }} else {{
        document.getElementById('map-active-target').textContent = `Colégios de ${{CURRENT_CITY.info.nm_municipio}}`;
      }}
      renderMap();
    }}

    function filterByPartyState(partido) {{
      activeCandidateFilter = partido;
      document.getElementById('map-active-target').textContent = `Prefeituras do ${{partido}}`;
      document.getElementById('btn-clear-filter').classList.remove('hidden');
      renderMap();
    }}

    function filterByCandidateCity(cand) {{
      activeCandidateFilter = cand;
      document.getElementById('map-active-target').textContent = cand.nome;
      document.getElementById('btn-clear-filter').classList.remove('hidden');
      renderMap();
    }}

    // ATIVA VISÃO MACRO DO ESTADO INTEIRO
    function selectStateView() {{
      VIEW_MODE = 'STATE';
      activeCandidateFilter = null;
      clearSearch();

      document.getElementById('toggle-view-state').className = 'px-3 py-1.5 rounded-lg font-bold transition-all bg-emerald-500 text-slate-950 shadow-md shadow-emerald-500/20';
      document.getElementById('toggle-view-city').className = 'px-3 py-1.5 rounded-lg font-bold text-slate-400 transition-all hover:text-white';
      document.getElementById('btn-back-state').classList.add('hidden');
      document.getElementById('btn-clear-filter').classList.add('hidden');
      document.getElementById('pill-ceara-state').className = 'city-pill px-3 py-1 rounded-lg bg-emerald-500/20 border border-emerald-500/40 text-emerald-300 font-bold shrink-0 flex items-center gap-1';

      document.querySelectorAll('.city-pill').forEach(pill => {{
        if (pill.id !== 'pill-ceara-state') {{
          pill.className = 'city-pill px-2.5 py-1 rounded-lg bg-slate-800/80 border border-white/10 text-slate-300 hover:bg-slate-700 transition-all shrink-0';
        }}
      }});

      updateStateUI();
    }}

    // ATUALIZA UI PARA O ESTADO INTEIRO
    function updateStateUI() {{
      const info = MACRO_DATA.info;

      // Stats Cards
      document.getElementById('title-eleitores').textContent = 'Eleitorado do Ceará';
      document.getElementById('stat-eleitores').textContent = info.total_eleitores.toLocaleString('pt-BR');
      document.getElementById('stat-muni-nome').textContent = '100% Eleitorado Estadual (184 Cidades)';

      document.getElementById('title-stat-2').textContent = 'Municípios do CE';
      document.getElementById('stat-locais').textContent = info.total_municipios;
      document.getElementById('desc-stat-2').textContent = 'Cidades com prefeitos apurados';

      document.getElementById('stat-secoes').textContent = info.total_secoes.toLocaleString('pt-BR');

      document.getElementById('title-stat-4').textContent = 'Maior Bancada Municipal';
      document.getElementById('stat-prefeito-nome').textContent = info.partido_lider;
      document.getElementById('stat-prefeito-votos').textContent = '68 Prefeituras Conquistadas';

      // Labels das Abas
      document.getElementById('tab-pref-label').textContent = 'Prefeituras & Partidos';
      document.getElementById('tab-ver-label').textContent = 'Maiores Cidades';
      document.getElementById('tab-bairros-label').textContent = 'Regiões do CE';
      document.getElementById('ver-filter-box').classList.add('hidden');

      // Map Controls
      document.getElementById('map-active-target').textContent = 'Todos os 184 Municípios do Ceará';
      document.getElementById('map-hint-text').textContent = 'Clique na cidade no mapa para mergulhar';

      renderStatePrefeiturasTab();
      renderStateMaioresCidadesTab();
      renderStateRegioesTab();
      renderGeral2026Tab(MACRO_DATA.geral_2026);

      resetMapView();
      renderMap();
    }}

    // Renderiza Lista de Partidos & Prefeituras do Estado
    function renderStatePrefeiturasTab() {{
      const container = document.getElementById('pref-list');
      container.innerHTML = '';
      const list = MACRO_DATA.partidos_prefeituras || [];

      list.forEach((p, idx) => {{
        const card = document.createElement('div');
        card.className = 'p-3 rounded-xl bg-slate-900/60 border border-white/5 hover:border-white/20 transition-all cursor-pointer';
        card.onclick = () => filterByPartyState(p.partido);

        card.innerHTML = `
          <div class="flex items-center justify-between gap-2 mb-1.5">
            <div class="flex items-center gap-2">
              <span class="w-6 h-6 rounded-lg font-bold font-mono text-xs flex items-center justify-center shrink-0" style="background: ${{p.cor}}22; color: ${{p.cor}}; border: 1px solid ${{p.cor}}44">
                ${{idx + 1}}
              </span>
              <div>
                <div class="font-bold text-sm text-white flex items-center gap-1.5">
                  <span>${{p.partido}}</span>
                  <span class="text-[10px] font-mono px-1.5 py-0.2 rounded bg-white/5 text-slate-300 font-bold">${{p.prefeituras}} prefeituras</span>
                </div>
                <div class="text-[11px] text-slate-400 font-mono">${{p.votos.toLocaleString('pt-BR')}} votos nominais</div>
              </div>
            </div>
            <div class="text-right shrink-0">
              <div class="font-display font-extrabold text-base text-white font-mono">${{p.pct}}%</div>
              <div class="text-[10px] text-slate-400 font-mono">do estado</div>
            </div>
          </div>
          <div class="w-full h-1.5 bg-slate-800 rounded-full overflow-hidden">
            <div class="h-full rounded-full" style="width: ${{p.pct}}%; background: ${{p.cor}}"></div>
          </div>
          <div class="mt-2 flex items-center justify-between text-[11px] text-slate-400">
            <span class="text-sky-400 text-[10px] font-semibold">📍 Clique para acender prefeituras no mapa</span>
            <span class="font-mono text-[10px]">${{p.prefeituras}} cidades</span>
          </div>
        `;
        container.appendChild(card);
      }});
    }}

    // Renderiza Maiores Cidades do Ceará
    function renderStateMaioresCidadesTab() {{
      const container = document.getElementById('ver-list');
      container.innerHTML = '';
      const list = CATALOG.slice(0, 30);

      list.forEach((c, idx) => {{
        const card = document.createElement('div');
        card.className = 'p-2.5 rounded-xl bg-slate-900/60 border border-white/5 hover:border-sky-500/30 transition-all flex items-center justify-between gap-2';
        card.innerHTML = `
          <div class="flex items-center gap-2 truncate">
            <span class="w-5 h-5 rounded font-mono text-[11px] font-bold bg-slate-800 text-slate-300 flex items-center justify-center shrink-0">
              ${{idx + 1}}
            </span>
            <div class="truncate">
              <div class="font-bold text-xs text-white truncate flex items-center gap-1.5">
                <span class="truncate">${{c.nome}}</span>
                <span class="text-[9px] font-mono px-1 py-0.2 rounded bg-sky-500/10 text-sky-300 font-bold">${{c.prefeito_eleito ? c.prefeito_eleito.partido : ''}}</span>
              </div>
              <div class="text-[10px] text-slate-400 font-mono">Prefeito: ${{c.prefeito_eleito ? c.prefeito_eleito.nome.split(' (')[0] : '---'}}</div>
            </div>
          </div>
          <div class="flex items-center gap-2 shrink-0">
            <div class="text-right font-mono">
              <div class="font-bold text-xs text-white">${{c.eleitores.toLocaleString('pt-BR')}}</div>
              <div class="text-[10px] text-slate-400">eleitores</div>
            </div>
            <button onclick="selectCity('${{c.cd}}')" class="px-2 py-1 rounded-lg bg-sky-500 hover:bg-sky-400 text-slate-950 font-bold text-[10px] transition-all">
              Explorar
            </button>
          </div>
        `;
        container.appendChild(card);
      }});
    }}

    // Renderiza Regiões do CE
    function renderStateRegioesTab() {{
      const container = document.getElementById('bairros-list');
      container.innerHTML = '';
      
      const regioes = [
        {{ nome: "Região Metropolitana de Fortaleza", cidades: "Fortaleza, Caucaia, Maracanaú, Aquiraz, Maranguape, etc.", eleitores: 2548200, pct: 36.7 }},
        {{ nome: "Cariri Cearense", cidades: "Juazeiro do Norte, Crato, Barbalha, Brejo Santo, Missão Velha, etc.", eleitores: 712400, pct: 10.3 }},
        {{ nome: "Região Norte / Sobral", cidades: "Sobral, Tianguá, Camocim, Granja, Acaraú, etc.", eleitores: 684100, pct: 9.9 }},
        {{ nome: "Sertão Central", cidades: "Quixadá, Quixeramobim, Canindé, Senador Pompeu, etc.", eleitores: 495000, pct: 7.1 }},
        {{ nome: "Litoral Oeste / Vale do Curu", cidades: "Itapipoca, Trairi, Pentecoste, Uruburetama, etc.", eleitores: 462000, pct: 6.7 }},
        {{ nome: "Vale do Jaguaribe", cidades: "Russas, Limoeiro do Norte, Morada Nova, Jaguaruana, etc.", eleitores: 418000, pct: 6.0 }},
        {{ nome: "Centro-Sul / Iguatu", cidades: "Iguatu, Icó, Várzea Alegre, Lavras da Mangabeira, etc.", eleitores: 379000, pct: 5.5 }}
      ];

      regioes.forEach((r, idx) => {{
        const card = document.createElement('div');
        card.className = 'p-3 rounded-xl bg-slate-900/60 border border-white/5 space-y-1.5';
        card.innerHTML = `
          <div class="flex items-center justify-between">
            <span class="font-bold text-sm text-white">${{r.nome}}</span>
            <span class="font-mono text-xs font-bold text-sky-400">${{r.pct}}%</span>
          </div>
          <div class="text-[11px] text-slate-400">${{r.cidades}}</div>
          <div class="flex items-center justify-between text-xs font-mono pt-1 border-t border-white/5">
            <span class="text-slate-400">Eleitorado da Região:</span>
            <span class="font-bold text-white">${{r.eleitores.toLocaleString('pt-BR')}} eleitores</span>
          </div>
        `;
        container.appendChild(card);
      }});
    }}

    // Renderiza Lista de Geral 2026
    function renderGeral2026Tab(dataset) {{
      const container = document.getElementById('geral-list');
      container.innerHTML = '';
      const g = dataset || (VIEW_MODE === 'STATE' ? MACRO_DATA.geral_2026 : CURRENT_CITY.geral_2026) || {{}};
      
      let list = [];
      if (currentSub2026 === 'gov') list = g.governador || [];
      else if (currentSub2026 === 'sen') list = g.senador || [];
      else if (currentSub2026 === 'depfed') list = g.dep_federal || [];
      else if (currentSub2026 === 'depest') list = g.dep_estadual || [];

      list.forEach((c, idx) => {{
        const card = document.createElement('div');
        card.className = 'p-2.5 rounded-xl bg-slate-900/60 border border-white/5 flex items-center justify-between text-xs';
        card.innerHTML = `
          <div class="flex items-center gap-2 truncate">
            <span class="font-mono text-slate-500 font-bold w-5">${{idx + 1}}</span>
            <div class="truncate">
              <div class="font-bold text-white truncate">${{c.nome}}</div>
              <div class="text-[10px] text-slate-400 font-mono">Nº ${{c.num}} &bull; ${{c.partido || '---'}}</div>
            </div>
          </div>
          <div class="text-right font-mono shrink-0">
            <div class="font-bold text-white">${{c.votos.toLocaleString('pt-BR')}}</div>
            <div class="text-[10px] text-sky-400">${{c.pct}}%</div>
          </div>
        `;
        container.appendChild(card);
      }});
    }}

    function setSubCargo2026(cargo) {{
      currentSub2026 = cargo;
      ['gov', 'sen', 'depfed', 'depest'].forEach(k => {{
        const btn = document.getElementById(`sub-${{k}}`);
        if (k === cargo) {{
          btn.className = 'px-2.5 py-1 rounded-lg bg-sky-500/20 text-sky-300 font-bold border border-sky-500/30';
        }} else {{
          btn.className = 'px-2.5 py-1 rounded-lg bg-slate-800 text-slate-400 hover:text-white font-medium';
        }}
      }});
      renderGeral2026Tab(VIEW_MODE === 'STATE' ? MACRO_DATA.geral_2026 : CURRENT_CITY.geral_2026);
    }}

    // ATUALIZA UI PARA MUNICÍPIO ESPECÍFICO
    function updateCityUI() {{
      const info = CURRENT_CITY.info;

      // Stats Cards
      document.getElementById('title-eleitores').textContent = 'Eleitorado da Cidade';
      document.getElementById('stat-eleitores').textContent = info.total_eleitores.toLocaleString('pt-BR');
      document.getElementById('stat-muni-nome').textContent = `${{info.nm_municipio}} (CE)`;

      document.getElementById('title-stat-2').textContent = 'Colégios Eleitorais';
      document.getElementById('stat-locais').textContent = info.total_locais.toLocaleString('pt-BR');
      document.getElementById('desc-stat-2').textContent = 'Locais com coordenadas GPS';

      document.getElementById('stat-secoes').textContent = info.total_secoes.toLocaleString('pt-BR');

      document.getElementById('title-stat-4').textContent = 'Prefeito Eleito 2024';
      const prefEleito = info.prefeito_eleito;
      if (prefEleito) {{
        document.getElementById('stat-prefeito-nome').textContent = prefEleito.nome;
        document.getElementById('stat-prefeito-votos').textContent = `${{prefEleito.votos.toLocaleString('pt-BR')}} votos (${{prefEleito.pct}}%)`;
      }} else {{
        document.getElementById('stat-prefeito-nome').textContent = "Não informado";
        document.getElementById('stat-prefeito-votos').textContent = "---";
      }}

      // Labels das Abas
      document.getElementById('tab-pref-label').textContent = 'Prefeito 2024';
      document.getElementById('tab-ver-label').textContent = 'Bancada Eleita';
      document.getElementById('tab-bairros-label').textContent = 'Bairros';
      document.getElementById('ver-filter-box').classList.remove('hidden');
      document.getElementById('ver-count-badge').textContent = `${{info.total_vereadores_eleitos || CURRENT_CITY.vereadores.filter(v => v.eleito).length}} Eleitos`;

      // Map Controls
      document.getElementById('map-active-target').textContent = `Colégios de ${{info.nm_municipio}}`;
      document.getElementById('map-hint-text').textContent = 'Clique na escola para ver votos detalhados';
      document.getElementById('btn-back-state').classList.remove('hidden');

      renderCityPrefeitosTab();
      renderCityVereadoresTab();
      renderCityBairrosTab();
      renderGeral2026Tab(CURRENT_CITY.geral_2026);

      resetMapView();
      renderMap();

      // Pílulas
      document.getElementById('toggle-view-state').className = 'px-3 py-1.5 rounded-lg font-bold text-slate-400 transition-all hover:text-white';
      document.getElementById('toggle-view-city').className = 'px-3 py-1.5 rounded-lg font-bold transition-all bg-sky-500 text-slate-950 shadow-md shadow-sky-500/20';
      document.getElementById('pill-ceara-state').className = 'city-pill px-3 py-1 rounded-lg bg-slate-800/80 border border-white/10 text-slate-300 hover:bg-slate-700 transition-all shrink-0 flex items-center gap-1';

      document.querySelectorAll('.city-pill').forEach(pill => {{
        if (pill.getAttribute('data-cd') === String(info.cd_municipio)) {{
          pill.className = 'city-pill px-2.5 py-1 rounded-lg bg-sky-500/20 border border-sky-500/40 text-sky-300 font-bold shrink-0';
        }} else if (pill.id !== 'pill-ceara-state') {{
          pill.className = 'city-pill px-2.5 py-1 rounded-lg bg-slate-800/80 border border-white/10 text-slate-300 hover:bg-slate-700 transition-all shrink-0';
        }}
      }});
    }}

    // Renderiza Lista de Prefeitos da Cidade
    function renderCityPrefeitosTab() {{
      const container = document.getElementById('pref-list');
      container.innerHTML = '';
      const list = CURRENT_CITY.prefeitos || [];

      list.forEach((p, idx) => {{
        const isWinner = p.eleito;
        const card = document.createElement('div');
        card.className = `p-3 rounded-xl border transition-all cursor-pointer ${{
          isWinner ? 'bg-gradient-to-r from-amber-950/20 to-slate-900 border-amber-500/30 hover:border-amber-400' : 'bg-slate-900/60 border-white/5 hover:border-white/20'
        }}`;
        card.onclick = () => filterByCandidateCity(p);

        card.innerHTML = `
          <div class="flex items-center justify-between gap-2 mb-1.5">
            <div class="flex items-center gap-2 truncate">
              <span class="w-6 h-6 rounded-lg ${{isWinner ? 'bg-amber-500 text-slate-950' : 'bg-slate-800 text-slate-400'}} font-bold font-mono text-xs flex items-center justify-center shrink-0">
                ${{isWinner ? '★' : idx + 1}}
              </span>
              <div class="truncate">
                <div class="font-bold text-sm text-white truncate flex items-center gap-1.5">
                  <span>${{p.nome}}</span>
                  ${{isWinner ? '<span class="text-[10px] font-mono px-1.5 py-0.2 rounded bg-amber-500/20 text-amber-300 border border-amber-500/30">ELEITO</span>' : ''}}
                </div>
                <div class="text-[11px] text-slate-400 font-mono">Número ${{p.num}} &bull; ${{p.partido || '---'}}</div>
              </div>
            </div>
            <div class="text-right shrink-0">
              <div class="font-display font-extrabold text-base text-white font-mono">${{p.pct}}%</div>
              <div class="text-[11px] text-slate-400 font-mono">${{p.votos.toLocaleString('pt-BR')}} votos</div>
            </div>
          </div>
          <div class="w-full h-1.5 bg-slate-800 rounded-full overflow-hidden">
            <div class="h-full ${{isWinner ? 'bg-amber-400' : 'bg-sky-500'}} rounded-full" style="width: ${{p.pct}}%"></div>
          </div>
          <div class="mt-2 flex items-center justify-between text-[11px] text-slate-400">
            <span class="text-sky-400 text-[10px] font-semibold">📍 Clique para ver votação por escola</span>
            <span class="font-mono text-[10px]">${{Object.keys(p.votos_por_local || {{}}).length}} escolas com votos</span>
          </div>
        `;
        container.appendChild(card);
      }});
    }}

    // Renderiza Lista de Vereadores da Cidade
    function renderCityVereadoresTab() {{
      const container = document.getElementById('ver-list');
      container.innerHTML = '';
      const list = CURRENT_CITY.vereadores || [];

      const filtered = vereadorFilterMode === 'eleitos' 
        ? list.filter(v => v.eleito)
        : list;

      if (filtered.length === 0) {{
        container.innerHTML = `<div class="p-6 text-center text-sm text-slate-400">Nenhum vereador encontrado com este filtro.</div>`;
        return;
      }}

      filtered.forEach((v, idx) => {{
        const isEleito = v.eleito;
        const card = document.createElement('div');
        card.className = `p-2.5 rounded-xl border transition-all cursor-pointer ${{
          isEleito ? 'bg-slate-900/80 border-emerald-500/25 hover:border-emerald-400' : 'bg-slate-900/40 border-white/5 hover:border-white/15'
        }}`;
        card.onclick = () => filterByCandidateCity(v);

        card.innerHTML = `
          <div class="flex items-center justify-between gap-2">
            <div class="flex items-center gap-2 truncate">
              <span class="w-5 h-5 rounded font-mono text-[11px] font-bold ${{isEleito ? 'bg-emerald-500/20 text-emerald-300' : 'bg-slate-800 text-slate-400'}} flex items-center justify-center shrink-0">
                ${{idx + 1}}
              </span>
              <div class="truncate">
                <div class="font-bold text-xs text-white truncate flex items-center gap-1.5">
                  <span class="truncate">${{v.nome}}</span>
                  ${{isEleito ? `<span class="text-[9px] font-mono px-1 py-0.2 rounded bg-emerald-500/20 text-emerald-300 shrink-0">${{v.situacao.replace('ELEITO POR ', '')}}</span>` : ''}}
                </div>
                <div class="text-[10px] text-slate-400 font-mono">Nº ${{v.num}} &bull; ${{v.partido}}</div>
              </div>
            </div>
            <div class="text-right shrink-0">
              <div class="font-mono font-bold text-xs text-white">${{v.votos.toLocaleString('pt-BR')}}</div>
              <div class="font-mono text-[10px] text-slate-400">${{v.pct}}%</div>
            </div>
          </div>
        `;
        container.appendChild(card);
      }});
    }}

    function filterVereadores(mode) {{
      vereadorFilterMode = mode;
      const btnEleitos = document.getElementById('filter-ver-eleitos');
      const btnTodos = document.getElementById('filter-ver-todos');
      if (mode === 'eleitos') {{
        btnEleitos.className = 'px-2.5 py-1 rounded-lg bg-emerald-500/20 text-emerald-300 font-bold border border-emerald-500/30';
        btnTodos.className = 'px-2.5 py-1 rounded-lg bg-slate-800 text-slate-400 hover:text-white font-medium';
      }} else {{
        btnTodos.className = 'px-2.5 py-1 rounded-lg bg-sky-500/20 text-sky-300 font-bold border border-sky-500/30';
        btnEleitos.className = 'px-2.5 py-1 rounded-lg bg-slate-800 text-slate-400 hover:text-white font-medium';
      }}
      renderCityVereadoresTab();
    }}

    // Renderiza Bairros da Cidade
    function renderCityBairrosTab() {{
      const container = document.getElementById('bairros-list');
      container.innerHTML = '';
      const bairros = CURRENT_CITY.bairros || [];

      bairros.forEach((b, idx) => {{
        const card = document.createElement('div');
        card.className = 'p-2.5 rounded-xl bg-slate-900/60 border border-white/5 flex items-center justify-between text-xs';
        card.innerHTML = `
          <div class="flex items-center gap-2 truncate">
            <span class="font-mono text-slate-500 font-bold w-4">${{idx + 1}}</span>
            <div>
              <div class="font-bold text-white truncate">${{b.bairro}}</div>
              <div class="text-[10px] text-slate-400 font-mono">${{b.locais_count}} colégio(s)</div>
            </div>
          </div>
          <div class="text-right font-mono">
            <div class="font-bold text-white">${{b.eleitores.toLocaleString('pt-BR')}}</div>
            <div class="text-[10px] text-slate-400">eleitores</div>
          </div>
        `;
        container.appendChild(card);
      }});
    }}

    // Alterna Abas Laterais
    function switchTab(tab) {{
      currentTab = tab;
      ['pref', 'ver', 'bairros', '2026'].forEach(t => {{
        const btn = document.getElementById(`tab-${{t}}`);
        const pane = document.getElementById(`pane-${{t}}`);
        if (t === tab) {{
          btn.className = 'tab-btn px-3 py-1.5 rounded-xl font-bold transition-all bg-sky-500/20 text-sky-300 border border-sky-500/30';
          pane.classList.remove('hidden');
        }} else {{
          btn.className = 'tab-btn px-3 py-1.5 rounded-xl font-semibold text-slate-400 hover:text-white transition-all';
          pane.classList.add('hidden');
        }}
      }});
    }}

    function setAno(ano) {{
      currentAno = ano;
      if (ano === '2026') {{
        switchTab('2026');
      }} else {{
        switchTab('pref');
      }}
    }}

    // Carregamento de Cidade via Fetch / Cache Local
    async function selectCity(cd) {{
      VIEW_MODE = 'CITY';
      hideDropdown();
      clearSearch();
      clearCandidateFilter();

      if (CITY_CACHE[cd]) {{
        CURRENT_CITY = CITY_CACHE[cd];
        updateCityUI();
        return;
      }}

      try {{
        document.getElementById('stat-muni-nome').textContent = "Carregando cidade...";
        const res = await fetch(`data/${{cd}}.json`);
        if (!res.ok) throw new Error('Falha na resposta do servidor');
        const data = await res.json();
        CITY_CACHE[cd] = data;
        CURRENT_CITY = data;
        updateCityUI();
      }} catch (err) {{
        console.error('Erro ao carregar cidade:', err);
        alert('Não foi possível carregar os dados deste município.');
      }}
    }}

    // Busca Instantânea com 184 Municípios
    function handleSearchInput(query) {{
      const q = query.trim().toLowerCase();
      const dropdown = document.getElementById('city-dropdown');
      const clearBtn = document.getElementById('clear-search');

      if (!q) {{
        clearBtn.classList.add('hidden');
        renderDropdownList(CATALOG.slice(0, 15));
        return;
      }}

      clearBtn.classList.remove('hidden');
      const filtered = CATALOG.filter(c => 
        c.nome.toLowerCase().includes(q) || 
        c.slug.includes(q) ||
        (c.prefeito_eleito && c.prefeito_eleito.nome.toLowerCase().includes(q))
      );

      renderDropdownList(filtered);
    }}

    function renderDropdownList(list) {{
      const dropdown = document.getElementById('city-dropdown');
      dropdown.innerHTML = '';

      if (list.length === 0) {{
        dropdown.innerHTML = '<div class="p-4 text-center text-xs text-slate-400">Nenhum município cearense encontrado.</div>';
        dropdown.classList.remove('hidden');
        return;
      }}

      list.forEach(c => {{
        const item = document.createElement('div');
        item.className = 'px-4 py-2.5 hover:bg-slate-800/80 cursor-pointer flex items-center justify-between transition-colors';
        item.onclick = () => selectCity(c.cd);
        item.innerHTML = `
          <div>
            <div class="font-bold text-sm text-white">${{c.nome}}</div>
            <div class="text-[11px] text-slate-400">Prefeito: ${{c.prefeito_eleito ? c.prefeito_eleito.nome.split(' (')[0] : '---'}}</div>
          </div>
          <div class="text-right font-mono">
            <div class="text-xs text-sky-400 font-bold">${{c.eleitores.toLocaleString('pt-BR')}}</div>
            <div class="text-[10px] text-slate-400">${{c.locais}} colégios</div>
          </div>
        `;
        dropdown.appendChild(item);
      }});

      dropdown.classList.remove('hidden');
    }}

    function showDropdown() {{
      const input = document.getElementById('city-search');
      if (!input.value.trim()) {{
        renderDropdownList(CATALOG.slice(0, 12));
      }} else {{
        handleSearchInput(input.value);
      }}
    }}

    function hideDropdown() {{
      setTimeout(() => {{
        document.getElementById('city-dropdown').classList.add('hidden');
      }}, 250);
    }}

    function clearSearch() {{
      const input = document.getElementById('city-search');
      input.value = '';
      document.getElementById('clear-search').classList.add('hidden');
      document.getElementById('city-dropdown').classList.add('hidden');
    }}

    document.addEventListener('click', (e) => {{
      const searchBox = document.getElementById('city-search');
      const dropdown = document.getElementById('city-dropdown');
      if (searchBox && dropdown && !searchBox.contains(e.target) && !dropdown.contains(e.target)) {{
        dropdown.classList.add('hidden');
      }}
    }});

    // BOOTSTRAP: INICIA NA VISÃO DO ESTADO INTEIRO
    window.onload = () => {{
      initMap();
      selectStateView();
    }};
  </script>

</body>
</html>"""

    with open(OUTPUT_HTML, 'w', encoding='utf-8') as f:
        f.write(html_template)

    size_kb = os.path.getsize(OUTPUT_HTML) / 1024
    print(f"[SUCESSO] Portal do Ceará (Macro Estadual + 184 Cidades) gerado em: {OUTPUT_HTML} ({size_kb:.1f} KB)!")

if __name__ == '__main__':
    build_portal()
