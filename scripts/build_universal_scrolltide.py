# -*- coding: utf-8 -*-
"""
Compilador do Portal Universal Scrolltide para Todos os Municípios do Ceará
Inclui Presidente da República (Lula vs Bolsonaro), Governador, Prefeito, Bancada e Voronoi.
"""
import os
import json

JUAZEIRO_RICH_PATH = "outputs/ce/data/14478_rich.json"
CITIES_INDEX_PATH = "outputs/ce/data/cities_index.json"
LEAFLET_CSS_PATH = "data/leaflet.min.css"
LEAFLET_JS_PATH = "data/leaflet.min.js"
OUTPUT_HTML = "outputs/ce/index.html"

CARTO_API_KEY = "cb1_4ujj_1_c9621ddb0ec90c4fddd3ff22"

def get_template():
    return """<!DOCTYPE html>
<html lang="pt-BR" class="dark scroll-smooth">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title id="page-title">Juazeiro do Norte &bull; Inteligência Eleitoral 2028</title>
  
  <!-- GOOGLE FONTS: Space Grotesk, Plus Jakarta Sans, JetBrains Mono -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Space+Grotesk:wght@500;600;700;800&display=swap" rel="stylesheet">
  
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
  
  <style>
/* Leaflet CSS */
__LEAFLET_CSS__

    :root {
      --bg-void: #04060a;
      --surface-glass: rgba(10, 14, 24, 0.75);
      --surface-card: rgba(13, 18, 30, 0.70);
      --border-subtle: rgba(255, 255, 255, 0.08);
      --border-hover: rgba(255, 255, 255, 0.20);
      --accent-cyan: #38bdf8;
      --accent-purple: #a855f7;
      --accent-emerald: #10b981;
    }

    body {
      font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
      background-color: var(--bg-void);
      color: #f1f5f9;
      min-height: 100vh;
      background-image: 
        radial-gradient(circle at 10% 0%, rgba(56, 189, 248, 0.12) 0%, transparent 45%),
        radial-gradient(circle at 90% 5%, rgba(168, 85, 247, 0.11) 0%, transparent 50%),
        radial-gradient(circle at 50% 45%, rgba(16, 185, 129, 0.05) 0%, transparent 55%),
        radial-gradient(rgba(255, 255, 255, 0.05) 1px, transparent 1px);
      background-size: 100% 100%, 100% 100%, 100% 100%, 28px 28px;
      background-attachment: fixed;
    }

    .font-display {
      font-family: 'Space Grotesk', sans-serif;
    }

    .font-mono {
      font-family: 'JetBrains Mono', monospace;
      font-variant-numeric: tabular-nums;
    }

    /* Scrolltide Signature Glassmorphism */
    .glass-dock {
      background: rgba(8, 11, 20, 0.85);
      backdrop-filter: blur(24px);
      -webkit-backdrop-filter: blur(24px);
      border: 1px solid var(--border-subtle);
      box-shadow: 0 16px 40px -10px rgba(0, 0, 0, 0.75), inset 0 1px 0 rgba(255, 255, 255, 0.12);
    }

    .glass-card {
      background: var(--surface-card);
      backdrop-filter: blur(20px);
      -webkit-backdrop-filter: blur(20px);
      border: 1px solid var(--border-subtle);
      border-radius: 1.25rem;
      box-shadow: 0 16px 36px -10px rgba(0, 0, 0, 0.65), inset 0 1px 0 rgba(255, 255, 255, 0.08);
      transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
    }
    .glass-card:hover {
      border-color: var(--border-hover);
      box-shadow: 0 24px 50px -12px rgba(0, 0, 0, 0.8), inset 0 1px 0 rgba(255, 255, 255, 0.15);
    }

    /* Ambient Top Light Bar */
    .card-light-bar {
      position: relative;
      overflow: hidden;
    }
    .card-light-bar::before {
      content: '';
      position: absolute;
      top: 0;
      left: 10%;
      right: 10%;
      height: 1px;
      background: linear-gradient(90deg, transparent, rgba(56, 189, 248, 0.4), transparent);
    }

    /* Custom Leaflet Dark UI */
    .leaflet-container {
      background: #080b12 !important;
      font-family: inherit;
    }
    .leaflet-bar a {
      background-color: rgba(13, 18, 30, 0.9) !important;
      color: #94a3b8 !important;
      border-bottom: 1px solid rgba(255, 255, 255, 0.1) !important;
      backdrop-filter: blur(12px);
    }
    .leaflet-bar a:hover {
      background-color: #1e293b !important;
      color: #ffffff !important;
    }
    .leaflet-control-layers {
      background: rgba(10, 14, 24, 0.9) !important;
      border: 1px solid rgba(255, 255, 255, 0.1) !important;
      border-radius: 12px !important;
      color: #e2e8f0 !important;
      backdrop-filter: blur(16px);
      box-shadow: 0 12px 30px rgba(0, 0, 0, 0.6) !important;
    }
    .leaflet-control-layers-expanded {
      padding: 10px 14px !important;
      font-size: 12px !important;
    }

    /* Radar Beacon Marker */
    .colegio-marker-container {
      display: flex;
      align-items: center;
      justify-content: center;
      position: relative;
      cursor: pointer;
    }
    .beacon-pulse {
      position: absolute;
      width: 100%;
      height: 100%;
      border-radius: inherit;
      animation: beacon-ping 2.5s cubic-bezier(0, 0, 0.2, 1) infinite;
      opacity: 0.6;
      pointer-events: none;
    }
    @keyframes beacon-ping {
      0% { transform: scale(1); opacity: 0.8; }
      70%, 100% { transform: scale(2.4); opacity: 0; }
    }

    .colegio-badge {
      display: flex;
      align-items: center;
      justify-content: center;
      color: #ffffff;
      font-family: 'JetBrains Mono', monospace;
      font-weight: 800;
      box-shadow: 0 4px 12px rgba(0,0,0,0.6), inset 0 1px 1px rgba(255,255,255,0.4);
      border: 2px solid rgba(255, 255, 255, 0.9);
      transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
      z-index: 10;
    }
    .colegio-marker-container:hover .colegio-badge {
      transform: scale(1.22);
      border-color: #38bdf8;
      box-shadow: 0 0 20px rgba(56, 189, 248, 0.8);
      z-index: 50;
    }
    .colegio-badge.selected {
      transform: scale(1.35) !important;
      border-color: #fbbf24 !important;
      box-shadow: 0 0 25px rgba(251, 191, 36, 0.9) !important;
      z-index: 100 !important;
    }

    /* Labels de Macrosetor e Bairro no Mapa */
    .regiao-label {
      background: transparent;
      border: none;
    }
    .regiao-label-tag {
      display: inline-block;
      font-family: 'Space Grotesk', sans-serif;
      font-weight: 800;
      letter-spacing: 0.05em;
      text-transform: uppercase;
      background: rgba(8, 11, 20, 0.75);
      border: 1px solid;
      backdrop-filter: blur(8px);
      border-radius: 9999px;
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.7);
      pointer-events: auto;
      white-space: nowrap;
      transition: transform 0.2s ease;
    }
    .regiao-label-tag:hover {
      transform: scale(1.08);
    }
    .regiao-label-tag.selected {
      background: rgba(255, 255, 255, 0.95) !important;
      color: #020617 !important;
      border-color: #ffffff !important;
      font-weight: 900 !important;
      transform: scale(1.15) !important;
      box-shadow: 0 0 25px rgba(255, 255, 255, 0.6) !important;
    }

    /* Tooltip Customizado */
    .custom-tooltip {
      background: rgba(10, 14, 24, 0.95) !important;
      backdrop-filter: blur(12px) !important;
      border: 1px solid rgba(255, 255, 255, 0.15) !important;
      border-radius: 10px !important;
      padding: 8px 12px !important;
      color: #f1f5f9 !important;
      box-shadow: 0 10px 25px rgba(0, 0, 0, 0.8) !important;
    }
    .custom-tooltip::before {
      border-top-color: rgba(10, 14, 24, 0.95) !important;
    }

    /* Custom Scrollbar */
    ::-webkit-scrollbar {
      width: 6px;
      height: 6px;
    }
    ::-webkit-scrollbar-track {
      background: rgba(0, 0, 0, 0.2);
    }
    ::-webkit-scrollbar-thumb {
      background: rgba(255, 255, 255, 0.15);
      border-radius: 3px;
    }
    ::-webkit-scrollbar-thumb:hover {
      background: rgba(255, 255, 255, 0.3);
    }

    /* Loading overlay */
    #city-loading-overlay {
      transition: opacity 0.25s ease-in-out;
    }
  </style>
</head>
<body class="flex flex-col antialiased selection:bg-sky-500 selection:text-white">

  <!-- OVERLAY DE CARREGAMENTO DE CIDADE -->
  <div id="city-loading-overlay" class="fixed inset-0 z-[9999] bg-black/70 backdrop-blur-md flex flex-col items-center justify-center opacity-0 pointer-events-none transition-opacity">
    <div class="relative w-16 h-16 mb-4">
      <div class="absolute inset-0 rounded-full border-4 border-sky-500/20"></div>
      <div class="absolute inset-0 rounded-full border-4 border-sky-400 border-t-transparent animate-spin"></div>
    </div>
    <div class="font-display font-extrabold text-white text-lg tracking-tight" id="loading-city-title">Carregando Município...</div>
    <p class="text-xs text-slate-400 font-mono mt-1">Carregando polígonos de Voronoi e histórico eleitoral</p>
  </div>

  <!-- ============================================================ -->
  <!-- 1. HEADER NAVEGAÇÃO FLUTUANTE & SELETOR DE MUNICÍPIO         -->
  <!-- ============================================================ -->
  <header class="sticky top-0 z-50 px-3 sm:px-6 py-3 w-full bg-slate-950/80 backdrop-blur-xl border-b border-white/[0.06]">
    <div class="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-3">
      
      <!-- Brand & City Tag -->
      <div class="flex items-center gap-3">
        <a href="#hero" class="flex items-center gap-3 group">
          <div id="brand-avatar" class="relative flex items-center justify-center w-10 h-10 rounded-xl bg-gradient-to-tr from-sky-500 via-indigo-600 to-purple-600 text-white font-display font-black text-sm shadow-[0_0_20px_rgba(56,189,248,0.4)] group-hover:scale-105 transition">
            JN
            <div class="absolute -bottom-0.5 -right-0.5 w-2.5 h-2.5 rounded-full bg-emerald-400 border-2 border-slate-950"></div>
          </div>
          <div>
            <div class="flex items-center gap-2">
              <span id="nav-city-name" class="font-display font-extrabold text-sm sm:text-base tracking-tight text-white uppercase">
                Juazeiro do Norte
              </span>
              <span class="text-[9px] font-mono font-bold px-2 py-0.5 rounded-full bg-sky-500/15 text-sky-300 border border-sky-400/30 tracking-wider uppercase">
                2028 STRATEGY
              </span>
            </div>
            <p class="text-[11px] text-slate-400 hidden sm:block">Inteligência Geoespacial &bull; Boletim por Colégio, Bairro & Macrozonas</p>
          </div>
        </a>
      </div>

      <!-- AUTOCOMPLETE DO MUNICÍPIO (184 CIDADES DO CEARÁ) -->
      <div class="relative w-full sm:w-72 lg:w-80 order-3 sm:order-2">
        <div class="relative flex items-center">
          <span class="absolute left-3 text-slate-400 pointer-events-none text-xs">🔍</span>
          <input 
            type="text" 
            id="city-search-input" 
            placeholder="Mudar município (ex: Fortaleza, Sobral, Crato...)" 
            autocomplete="off"
            onfocus="showCityDropdown()"
            oninput="filterCityDropdown(this.value)"
            class="w-full bg-slate-900/90 border border-white/[0.12] rounded-xl pl-8 pr-8 py-1.5 text-xs font-medium text-white placeholder-slate-400 focus:outline-none focus:border-sky-400 focus:ring-1 focus:ring-sky-400 transition"
          />
          <button id="btn-clear-search" onclick="clearCitySearch()" class="hidden absolute right-2.5 text-slate-400 hover:text-white text-xs">✕</button>
        </div>

        <!-- DROPDOWN DOS 184 MUNICÍPIOS -->
        <div id="city-dropdown-menu" class="hidden absolute z-50 left-0 right-0 mt-2 max-h-72 overflow-y-auto rounded-xl glass-dock border border-white/[0.15] shadow-2xl p-1.5 divide-y divide-white/[0.05]">
          <!-- Populado via JS -->
        </div>
      </div>

      <!-- Quick Section Anchor Links -->
      <nav class="hidden xl:flex items-center gap-1 text-xs font-semibold text-slate-300 order-2 sm:order-3">
        <a href="#mapa" class="px-2.5 py-1.5 rounded-lg hover:text-white hover:bg-white/[0.04] transition">🗺️ Mapa Tático</a>
        <a href="#bairros" id="nav-link-bairros" class="px-2.5 py-1.5 rounded-lg hover:text-white hover:bg-white/[0.04] transition">🏘️ 34 Bairros</a>
        <a href="#duelo" class="px-2.5 py-1.5 rounded-lg hover:text-white hover:bg-white/[0.04] transition">⚖️ Duelo Executivo</a>
        <a href="#eleitos" id="nav-eleitos-link" class="px-2.5 py-1.5 rounded-lg hover:text-white hover:bg-white/[0.04] transition">🏛️ Bancada Eleita</a>
        <a href="#macrosetores" id="nav-link-macrosetores" class="px-2.5 py-1.5 rounded-lg hover:text-white hover:bg-white/[0.04] transition">📍 Macrosetores</a>
      </nav>

      <!-- SELETOR DE ANO (Hardware Segmented Switch) -->
      <div class="flex items-center gap-1 bg-black/50 p-1 rounded-xl border border-white/[0.08] backdrop-blur-md order-2 sm:order-4">
        <button id="btn-ano-2024" onclick="setAno(2024)" class="px-3.5 py-1.5 rounded-lg text-xs font-bold transition-all bg-gradient-to-r from-sky-500/25 to-indigo-500/25 text-white border border-sky-400/35 shadow-[0_0_15px_rgba(56,189,248,0.25)]">
          🏛️ 2024 &bull; Municipal
        </button>
        <button id="btn-ano-2026" onclick="setAno(2026)" class="px-3.5 py-1.5 rounded-lg text-xs font-medium transition-all text-slate-400 hover:text-white hover:bg-white/[0.04]">
          🇧🇷 2026 &bull; Geral
        </button>
      </div>

    </div>

    <!-- Quick City Access Pills Row -->
    <div class="max-w-7xl mx-auto mt-2.5 px-1 flex items-center gap-1.5 overflow-x-auto text-[11px] scrollbar-none">
      <span class="text-slate-500 text-[10px] uppercase font-mono tracking-wider shrink-0 mr-1">Atalhos Ceará:</span>
      <button onclick="switchCity('14478')" class="city-pill px-2.5 py-1 rounded-lg bg-white/[0.04] hover:bg-sky-500/20 text-slate-300 hover:text-white border border-white/[0.08] hover:border-sky-400/40 transition shrink-0 font-medium">Juazeiro do Norte</button>
      <button onclick="switchCity('13897')" class="city-pill px-2.5 py-1 rounded-lg bg-white/[0.04] hover:bg-sky-500/20 text-slate-300 hover:text-white border border-white/[0.08] hover:border-sky-400/40 transition shrink-0 font-medium">Fortaleza</button>
      <button onclick="switchCity('13730')" class="city-pill px-2.5 py-1 rounded-lg bg-white/[0.04] hover:bg-sky-500/20 text-slate-300 hover:text-white border border-white/[0.08] hover:border-sky-400/40 transition shrink-0 font-medium">Caucaia</button>
      <button onclick="switchCity('15598')" class="city-pill px-2.5 py-1 rounded-lg bg-white/[0.04] hover:bg-sky-500/20 text-slate-300 hover:text-white border border-white/[0.08] hover:border-sky-400/40 transition shrink-0 font-medium">Sobral</button>
      <button onclick="switchCity('13854')" class="city-pill px-2.5 py-1 rounded-lg bg-white/[0.04] hover:bg-sky-500/20 text-slate-300 hover:text-white border border-white/[0.08] hover:border-sky-400/40 transition shrink-0 font-medium">Crato</button>
      <button onclick="switchCity('15857')" class="city-pill px-2.5 py-1 rounded-lg bg-white/[0.04] hover:bg-sky-500/20 text-slate-300 hover:text-white border border-white/[0.08] hover:border-sky-400/40 transition shrink-0 font-medium">Maracanaú</button>
      <button onclick="switchCity('14290')" class="city-pill px-2.5 py-1 rounded-lg bg-white/[0.04] hover:bg-sky-500/20 text-slate-300 hover:text-white border border-white/[0.08] hover:border-sky-400/40 transition shrink-0 font-medium">Itapipoca</button>
      <button onclick="switchCity('14117')" class="city-pill px-2.5 py-1 rounded-lg bg-white/[0.04] hover:bg-sky-500/20 text-slate-300 hover:text-white border border-white/[0.08] hover:border-sky-400/40 transition shrink-0 font-medium">Iguatu</button>
      <button onclick="switchCity('14958')" class="city-pill px-2.5 py-1 rounded-lg bg-white/[0.04] hover:bg-sky-500/20 text-slate-300 hover:text-white border border-white/[0.08] hover:border-sky-400/40 transition shrink-0 font-medium">Pedra Branca</button>
      <button onclick="switchCity('13498')" class="city-pill px-2.5 py-1 rounded-lg bg-white/[0.04] hover:bg-sky-500/20 text-slate-300 hover:text-white border border-white/[0.08] hover:border-sky-400/40 transition shrink-0 font-medium">Brejo Santo</button>
      <button onclick="switchCity('13374')" class="city-pill px-2.5 py-1 rounded-lg bg-white/[0.04] hover:bg-sky-500/20 text-slate-300 hover:text-white border border-white/[0.08] hover:border-sky-400/40 transition shrink-0 font-medium">Barbalha</button>
    </div>
  </header>

  <!-- ============================================================ -->
  <!-- 2. EDITORIAL HERO SECTION (Scrolltide Cinematic Headline)    -->
  <!-- ============================================================ -->
  <section id="hero" class="max-w-7xl mx-auto px-4 sm:px-6 pt-8 pb-6 w-full">
    
    <!-- Eyebrow Pill -->
    <div id="hero-eyebrow" class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/[0.03] border border-white/[0.08] text-xs font-mono text-slate-300 mb-4 backdrop-blur">
      <span class="relative flex h-2 w-2">
        <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
        <span class="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
      </span>
      <span id="hero-eyebrow-text">BASE OFICIAL TRE-CE &bull; 674 SEÇÕES &bull; 109 COLÉGIOS &bull; 34 BAIRROS MAPEADOS</span>
    </div>

    <!-- Massive Cinematic Headline -->
    <div class="max-w-4xl">
      <h1 class="font-display font-extrabold text-3xl sm:text-5xl lg:text-6xl tracking-tight text-white leading-[1.08]">
        A Batalha dos Votos em <br>
        <span id="hero-city-name" class="bg-gradient-to-r from-sky-400 via-indigo-300 to-purple-400 bg-clip-text text-transparent">
          Juazeiro do Norte.
        </span>
      </h1>
      <p id="hero-desc-text" class="mt-4 text-base sm:text-lg text-slate-400 font-light max-w-2xl leading-relaxed">
        Plataforma analítica geoespacial para planejamento de mandato e campanha eleitoral. Analise a votação por colégio eleitoral, pelos bairros territoriais e pelas macrozonas estratégicas.
      </p>
    </div>

    <!-- 4 HUD KPI Telemetry Cards -->
    <div class="grid grid-cols-2 md:grid-cols-4 gap-3.5 sm:gap-4 mt-8">
      
      <!-- KPI 1: Eleitores -->
      <div class="glass-card p-4 card-light-bar">
        <div class="flex items-center justify-between text-slate-400 text-xs font-display font-semibold uppercase tracking-wider mb-1">
          <span>Eleitorado Apto</span>
          <span class="text-sky-400 font-mono text-[10px]" id="kpi-eleitores-tag">OFICIAL TRE</span>
        </div>
        <div class="text-2xl sm:text-3xl font-mono font-extrabold text-white tracking-tight" id="kpi-eleitores-val">196.199</div>
        <div class="text-[11px] text-slate-400 mt-1" id="kpi-eleitores-sub">Votantes aptos no município</div>
      </div>

      <!-- KPI 2: Bairros & Seções -->
      <div class="glass-card p-4 card-light-bar">
        <div class="flex items-center justify-between text-slate-400 text-xs font-display font-semibold uppercase tracking-wider mb-1">
          <span>Bairros & Seções</span>
          <span class="text-emerald-400 font-mono text-[10px]" id="kpi-bairros-badge">34 Bairros</span>
        </div>
        <div class="text-2xl sm:text-3xl font-mono font-extrabold text-emerald-400 tracking-tight" id="kpi-secoes-val">674 <span class="text-sm font-normal text-slate-400">seções</span></div>
        <div class="text-[11px] text-slate-400 mt-1" id="kpi-colegios-sub">109 locais de votação ativos</div>
      </div>

      <!-- KPI 3: Vencedor 2024 -->
      <div class="glass-card p-4 card-light-bar">
        <div class="flex items-center justify-between text-slate-400 text-xs font-display font-semibold uppercase tracking-wider mb-1">
          <span>Prefeito (2024)</span>
          <span class="text-sky-400 font-mono text-[10px]" id="kpi-pref-pct">53,2%</span>
        </div>
        <div class="text-xl sm:text-2xl font-mono font-extrabold text-sky-400 tracking-tight truncate" id="kpi-pref-nome">Glêdson Bezerra</div>
        <div class="text-[11px] text-slate-400 mt-1 font-mono" id="kpi-pref-sub">83.504 votos</div>
      </div>

      <!-- KPI 4: Líder Presidente 2026 -->
      <div class="glass-card p-4 card-light-bar">
        <div class="flex items-center justify-between text-slate-400 text-xs font-display font-semibold uppercase tracking-wider mb-1">
          <span id="kpi-pres-title">Presidente (2026)</span>
          <span class="text-rose-400 font-mono text-[10px]" id="kpi-pres-pct">--%</span>
        </div>
        <div class="text-xl sm:text-2xl font-mono font-extrabold text-rose-400 tracking-tight truncate" id="kpi-pres-nome">--</div>
        <div class="text-[11px] text-slate-400 mt-1 font-mono" id="kpi-pres-sub">Votos no município</div>
      </div>

    </div>

  </section>

  <!-- ============================================================ -->
  <!-- 3. CENTRO DE COMANDO GEOESPACIAL: MAPA & DOSSIÊ (#mapa)      -->
  <!-- ============================================================ -->
  <section id="mapa" class="max-w-7xl mx-auto px-4 sm:px-6 py-6 w-full">
    
    <!-- Sub-dock de Controle do Mapa -->
    <div class="glass-dock rounded-2xl py-2.5 px-4 flex flex-wrap items-center justify-between gap-3 border border-white/[0.08] mb-4">
      
      <!-- Alternador do Cargo na Bolinha -->
      <div class="flex items-center gap-2">
        <span class="text-xs font-mono uppercase tracking-wider text-slate-400 font-semibold flex items-center gap-1.5">
          <span class="w-2 h-2 rounded-full bg-sky-400 animate-pulse"></span>
          Camada no Mapa:
        </span>
        <div id="cargo-selector-group" class="flex items-center gap-1 bg-black/40 p-1 rounded-xl border border-white/[0.06]">
          <!-- Populado dinamicamente: Presidente, Governador, Deputados, etc. -->
        </div>
      </div>

      <!-- Filtro de Busca Rápida de Colégio / Bairro -->
      <div class="flex items-center gap-2 flex-grow max-w-xs">
        <div class="relative w-full">
          <span class="absolute left-3 top-2 text-slate-500 text-xs">📍</span>
          <input 
            type="text" 
            id="busca-colegio"
            placeholder="Buscar colégio ou bairro..." 
            oninput="onBuscaColegio(this.value)"
            class="w-full bg-slate-900/80 border border-white/[0.08] rounded-xl pl-8 pr-3 py-1.5 text-xs text-white placeholder-slate-400 focus:outline-none focus:border-sky-400 focus:ring-1 focus:ring-sky-400 transition"
          >
        </div>
      </div>

      <!-- Botões de Modo Territorial (Macrosetores vs 34 Bairros vs Zonas TRE) -->
      <div class="flex items-center gap-1 bg-black/40 p-1 rounded-xl border border-white/[0.06]">
        <button id="btn-mode-setores" onclick="setTerritorioMode('setores')" class="px-2.5 py-1 rounded-lg text-xs font-bold bg-sky-500/20 text-sky-300 border border-sky-400/35 transition">
          Macrosetores
        </button>
        <button id="btn-mode-bairros" onclick="setTerritorioMode('bairros')" class="px-2.5 py-1 rounded-lg text-xs font-medium text-slate-400 hover:text-white transition">
          Bairros
        </button>
        <button id="btn-mode-zonas" onclick="setTerritorioMode('zonas')" class="px-2.5 py-1 rounded-lg text-xs font-medium text-slate-400 hover:text-white transition">
          Zonas TRE
        </button>
        <button id="btn-mode-none" onclick="setTerritorioMode('none')" class="px-2.5 py-1 rounded-lg text-xs font-medium text-slate-400 hover:text-white transition">
          Ocultar
        </button>
      </div>

      <!-- Reset View Button -->
      <button onclick="resetMapView()" class="px-3 py-1.5 rounded-xl text-xs font-semibold text-slate-300 hover:text-white bg-white/[0.04] hover:bg-white/[0.08] border border-white/[0.08] transition flex items-center gap-1.5">
        <span>🎯</span> Resetar Zoom
      </button>

    </div>

    <!-- Container Split: Mapa Tático (Esquerda) e Dossiê Lateral (Direita) -->
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start">
      
      <!-- MAPA TÁTICO PRINCIPAL (Lado Esquerdo - 7 ou 8 colunas) -->
      <div class="lg:col-span-7 xl:col-span-8 glass-card overflow-hidden relative border border-white/[0.08] shadow-2xl h-[620px] rounded-2xl flex flex-col">
        
        <!-- Elemento Leaflet -->
        <div id="map" class="w-full h-full z-0"></div>

        <!-- Floating Tactical HUD Overlay (Canto Inferior Esquerdo do Mapa) -->
        <div class="absolute bottom-4 left-4 z-[400] glass-dock rounded-xl p-3 border border-white/[0.1] max-w-xs shadow-2xl hidden sm:block pointer-events-auto">
          <div class="flex items-center justify-between gap-2 mb-1.5">
            <span class="text-[10px] font-mono font-bold text-sky-400 uppercase tracking-wider flex items-center gap-1.5">
              <span class="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-ping"></span>
              LEGENDA ATIVA
            </span>
            <span id="map-legend-title" class="text-[10px] font-mono text-slate-400 font-semibold truncate">Macrosetores</span>
          </div>
          <div id="map-legend-content" class="text-xs text-slate-300 space-y-1">
            <!-- Populado dinamicamente -->
          </div>
        </div>

        <!-- Indicador de Cores dos Partidos no Canto Superior Esquerdo -->
        <div class="absolute top-4 left-4 z-[400] glass-dock rounded-xl px-3 py-1.5 border border-white/[0.1] text-[10px] font-mono text-slate-300 flex items-center gap-3 hidden md:flex pointer-events-none">
          <span class="flex items-center gap-1"><span class="w-2 h-2 rounded-full bg-rose-600"></span> PT (13)</span>
          <span class="flex items-center gap-1"><span class="w-2 h-2 rounded-full bg-emerald-600"></span> PL (22)</span>
          <span class="flex items-center gap-1"><span class="w-2 h-2 rounded-full bg-sky-500"></span> PODE / PP / REP</span>
          <span class="flex items-center gap-1"><span class="w-2 h-2 rounded-full bg-blue-600"></span> UNIÃO / PSDB</span>
          <span class="flex items-center gap-1"><span class="w-2 h-2 rounded-full bg-amber-500"></span> PDT / PRD</span>
        </div>

      </div>

      <!-- DOSSIÊ ELEITORAL LATERAL (#dossier-card) (Lado Direito - 5 ou 4 colunas) -->
      <div id="dossier-card" class="lg:col-span-5 xl:col-span-4 glass-card p-5 border border-white/[0.08] shadow-2xl flex flex-col h-[620px] rounded-2xl overflow-hidden card-light-bar">
        
        <!-- Cabeçalho do Dossiê -->
        <div class="border-b border-white/[0.08] pb-3 shrink-0">
          <div class="flex items-center justify-between mb-2">
            <span id="badge-tipo" class="px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold tracking-wider uppercase bg-sky-500/15 text-sky-300 border border-sky-400/30">
              Visão Geral Consolidada
            </span>
            <span id="badge-zona" class="font-mono text-[11px] text-slate-400 font-semibold">Juazeiro do Norte</span>
          </div>

          <h3 id="local-nome" class="font-display font-extrabold text-lg sm:text-xl text-white tracking-tight leading-tight line-clamp-2">
            Resultado Geral da Cidade (109 Colégios)
          </h3>
          <p id="local-bairro" class="text-xs text-sky-400 font-medium mt-1 truncate">
            Todos os 34 Bairros Mapeados
          </p>
          <p id="local-endereco" class="text-[11px] text-slate-400 mt-0.5 truncate">
            Toque em qualquer setor no mapa para ver seu apanhado geral ou em uma escola para abrir seu boletim
          </p>

          <!-- Telemetria Rápida da Unidade / Região -->
          <div class="grid grid-cols-2 gap-2 mt-3 pt-2.5 border-t border-white/[0.06]">
            <div class="bg-black/30 p-2 rounded-lg border border-white/[0.04]">
              <span class="text-[10px] font-mono text-slate-400 uppercase">Eleitores Aptos</span>
              <div id="local-eleitores" class="text-sm font-mono font-bold text-white mt-0.5">196.199</div>
            </div>
            <div class="bg-black/30 p-2 rounded-lg border border-white/[0.04]">
              <span class="text-[10px] font-mono text-slate-400 uppercase">Seções Ativas</span>
              <div id="local-secoes" class="text-sm font-mono font-bold text-emerald-400 mt-0.5">674 seções</div>
            </div>
          </div>

          <!-- Botão Voltar para Cidade Toda (Aparece quando algo é selecionado) -->
          <button id="btn-voltar-cidade" onclick="desmarcarTudo()" class="hidden w-full mt-2.5 py-1.5 px-3 rounded-lg text-xs font-semibold bg-white/[0.06] hover:bg-white/[0.1] text-slate-200 border border-white/[0.08] transition flex items-center justify-center gap-1.5">
            <span>&larr;</span> Voltar para Visão Geral da Cidade
          </button>
        </div>

        <!-- Conteúdo do Dossiê com Scroll Interno -->
        <div id="dossier-scroll-area" class="overflow-y-auto pr-1 flex-grow space-y-4 pt-3">
          
          <!-- SELETOR INTERNO DO DOSSIÊ (2024 vs 2026) -->
          <div id="boletim-2024-container">
            
            <!-- SEÇÃO PREFEITO 2024 -->
            <div>
              <div class="flex items-center justify-between mb-2">
                <span class="text-xs font-display font-bold uppercase tracking-wider text-slate-300 flex items-center gap-1.5">
                  <span class="w-2 h-2 rounded-full bg-sky-400"></span> Prefeito (Resultado 2024)
                </span>
                <span class="text-[10px] font-mono text-slate-400" id="badge-pref-scope">1º Turno Oficial</span>
              </div>

              <!-- Top 2 Cards do Duelo de Prefeito -->
              <div class="grid grid-cols-2 gap-2.5" id="pref-top2-cards">
                <!-- Injetado via JS -->
              </div>

              <!-- Outros Candidatos a Prefeito (Collapsible / Pequeno) -->
              <div class="mt-2.5 space-y-1.5 text-xs" id="pref-outros-list">
                <!-- Injetado via JS -->
              </div>
            </div>

            <!-- SEÇÃO VEREADOR 2024 -->
            <div class="pt-3 border-t border-white/[0.06] mt-4">
              <div class="flex items-center justify-between mb-2">
                <div>
                  <span class="text-xs font-display font-bold uppercase tracking-wider text-slate-300 flex items-center gap-1.5">
                    <span class="w-2 h-2 rounded-full bg-emerald-400"></span> Vereador &bull; Votação Nominal
                  </span>
                  <span class="text-[10px] text-slate-500 font-mono block" id="badge-ver-total">Top parlamentares no local</span>
                </div>
                
                <!-- Filtro Vereador: Todos vs Apenas Eleitos -->
                <div class="flex items-center gap-1 bg-black/40 p-0.5 rounded-lg border border-white/[0.06]">
                  <button id="btn-filter-ver-todos" onclick="setFiltroEleitos('ver', 'todos')" class="px-2 py-0.5 rounded font-bold bg-emerald-600/30 text-emerald-200 border border-emerald-500/40 transition text-[10px]">
                    Todos
                  </button>
                  <button id="btn-filter-ver-eleitos" onclick="setFiltroEleitos('ver', 'eleitos')" class="px-2 py-0.5 rounded font-medium text-slate-400 hover:text-white transition text-[10px]">
                    Eleitos
                  </button>
                </div>
              </div>

              <!-- Lista de Vereadores -->
              <div class="space-y-1.5" id="ver-list">
                <!-- Injetado via JS -->
              </div>
            </div>

          </div>

          <!-- CONTAINER 2026 GERAL (Alternado quando currentAno === 2026) -->
          <div id="boletim-2026-container" class="hidden space-y-4">
            
            <!-- PRESIDENTE 2º TURNO (Lula 13 vs Bolsonaro 22) -->
            <div>
              <div class="flex items-center justify-between mb-2">
                <span class="text-xs font-display font-bold uppercase tracking-wider text-slate-300 flex items-center gap-1.5">
                  <span class="w-2 h-2 rounded-full bg-rose-500"></span> Presidente da República (2º Turno 2026)
                </span>
                <span class="text-[10px] font-mono text-slate-400">Oficial TSE</span>
              </div>
              <div class="grid grid-cols-2 gap-2.5" id="pres-top2-cards">
                <!-- Injetado via JS -->
              </div>
              <!-- 1º Turno Destaques -->
              <div class="mt-2.5 space-y-1" id="pres-t1-list">
                <!-- Injetado via JS -->
              </div>
            </div>

            <!-- GOVERNADOR 2026 -->
            <div class="pt-3 border-t border-white/[0.06]">
              <div class="flex items-center justify-between mb-2">
                <span class="text-xs font-display font-bold uppercase tracking-wider text-slate-300 flex items-center gap-1.5">
                  <span class="w-2 h-2 rounded-full bg-purple-500"></span> Governador do Estado (2026)
                </span>
                <span class="text-[10px] font-mono text-slate-400">Votação Geral</span>
              </div>
              <div class="grid grid-cols-2 gap-2.5" id="gov-top2-cards">
                <!-- Injetado via JS -->
              </div>
            </div>

            <!-- DEPUTADO ESTADUAL (ALECE) -->
            <div class="pt-3 border-t border-white/[0.06]">
              <div class="flex items-center justify-between mb-2">
                <div>
                  <span class="text-xs font-display font-bold uppercase tracking-wider text-slate-300 flex items-center gap-1.5">
                    <span class="w-2 h-2 rounded-full bg-cyan-400"></span> Deputado Estadual (2026)
                  </span>
                  <span class="text-[10px] text-slate-500 font-mono block" id="badge-de-total">Votos na região</span>
                </div>
                
                <!-- Filtro Deputado: Todos vs Apenas Eleitos -->
                <div class="flex items-center gap-1 bg-black/40 p-0.5 rounded-lg border border-white/[0.06]">
                  <button id="btn-filter-de-todos" onclick="setFiltroEleitos('de', 'todos')" class="px-2 py-0.5 rounded font-bold bg-sky-600/30 text-sky-200 border border-sky-500/40 transition text-[10px]">
                    Todos
                  </button>
                  <button id="btn-filter-de-eleitos" onclick="setFiltroEleitos('de', 'eleitos')" class="px-2 py-0.5 rounded font-medium text-slate-400 hover:text-white transition text-[10px]">
                    Eleitos
                  </button>
                </div>
              </div>

              <!-- Lista de Deputados Estaduais -->
              <div class="space-y-1.5" id="de-list">
                <!-- Injetado via JS -->
              </div>
            </div>

            <!-- DEPUTADO FEDERAL & SENADOR -->
            <div class="pt-3 border-t border-white/[0.06]">
              <span class="text-xs font-display font-bold uppercase tracking-wider text-slate-300 block mb-2">
                Deputado Federal & Senador (2026)
              </span>
              <div class="grid grid-cols-1 gap-2" id="df-summary">
                <!-- Injetado via JS -->
              </div>
            </div>

          </div>

        </div>

      </div>

    </div>

  </section>

  <!-- ============================================================ -->
  <!-- 4. SEÇÃO COMPLETA: OS BAIRROS DO MUNICÍPIO (#bairros)        -->
  <!-- ============================================================ -->
  <section id="bairros" class="max-w-7xl mx-auto px-4 sm:px-6 py-10 w-full border-t border-white/[0.06]">
    
    <div class="flex flex-col md:flex-row md:items-end justify-between gap-4 mb-6">
      <div>
        <div class="flex items-center gap-2 mb-1">
          <span class="text-[11px] font-mono uppercase tracking-wider text-emerald-400 font-bold">// DIVISÃO TERRITORIAL POR BAIRROS</span>
          <span id="bairros-counter-badge" class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">34 BAIRROS</span>
        </div>
        <h2 id="bairros-section-title" class="font-display font-extrabold text-2xl sm:text-3xl text-white">Os 34 Bairros de Juazeiro do Norte</h2>
        <p id="bairros-section-desc" class="text-xs text-slate-400 mt-1 max-w-xl">Ranking de densidade eleitoral, total de seções e liderança de votos por bairro no município.</p>
      </div>

      <!-- Filtro de Bairros -->
      <div class="w-full md:w-72">
        <div class="relative">
          <span class="absolute left-3 top-2.5 text-slate-500 text-xs">🔍</span>
          <input 
            type="text" 
            placeholder="Buscar por nome do bairro..." 
            oninput="filtrarGridBairros(this.value)"
            class="w-full bg-slate-900/80 border border-white/[0.08] rounded-xl pl-8 pr-3 py-2 text-xs text-white placeholder-slate-400 focus:outline-none focus:border-emerald-400 transition"
          >
        </div>
      </div>
    </div>

    <!-- Grid dos Cards de Bairros -->
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4" id="grid-34-bairros">
      <!-- Renderizado via JS -->
    </div>

  </section>

  <!-- ============================================================ -->
  <!-- 5. SEÇÃO: DUELO EXECUTIVO (#duelo)                           -->
  <!-- ============================================================ -->
  <section id="duelo" class="max-w-7xl mx-auto px-4 sm:px-6 py-10 w-full border-t border-white/[0.06]">
    <div class="flex flex-wrap items-baseline justify-between gap-2 mb-6">
      <div>
        <span class="text-[11px] font-mono uppercase tracking-wider text-sky-400 font-bold">// COMPARATIVO EXECUTIVO</span>
        <h2 id="duelo-section-title" class="font-display font-extrabold text-2xl sm:text-3xl text-white mt-1">O Duelo pelo Poder em Juazeiro do Norte</h2>
      </div>
      <p class="text-xs text-slate-400 max-w-md">Comparativo direto da votação majoritária de 2024 (Prefeitura) e Presidência da República no município.</p>
    </div>

    <div class="grid grid-cols-1 md:grid-cols-2 gap-6" id="duelo-cards-container">
      <!-- Renderizado dinamicamente via JS -->
    </div>
  </section>

  <!-- ============================================================ -->
  <!-- 6. SEÇÃO: BANCADA ELEITA (#eleitos)                          -->
  <!-- ============================================================ -->
  <section id="eleitos" class="max-w-7xl mx-auto px-4 sm:px-6 py-10 w-full border-t border-white/[0.06]">
    <div class="flex flex-col md:flex-row md:items-end justify-between gap-4 mb-6">
      <div>
        <div class="flex items-center gap-2 mb-1">
          <span id="bancada-eyebrow" class="text-[11px] font-mono uppercase tracking-wider text-emerald-400 font-bold">// CÂMARA MUNICIPAL DE JUAZEIRO DO NORTE</span>
          <span id="bancada-counter-badge" class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">21 VAGAS</span>
        </div>
        <h2 id="bancada-title" class="font-display font-extrabold text-2xl sm:text-3xl text-white">Os 21 Vereadores Eleitos (Mandato 2025–2028)</h2>
        <p id="bancada-desc" class="text-xs text-slate-400 mt-1 max-w-xl">Lista oficial dos parlamentares municipais eleitos com o quociente eleitoral e votação consolidada no município.</p>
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
  </section>

  <!-- ============================================================ -->
  <!-- 7. SEÇÃO: MACROSETORES TERRITORIAIS (#macrosetores)          -->
  <!-- ============================================================ -->
  <section id="macrosetores" class="max-w-7xl mx-auto px-4 sm:px-6 py-10 w-full border-t border-white/[0.06]">
    <div class="flex flex-wrap items-baseline justify-between gap-2 mb-6">
      <div>
        <span class="text-[11px] font-mono uppercase tracking-wider text-purple-400 font-bold">// DIVISÃO TERRITORIAL ESTRATÉGICA</span>
        <h2 id="macrosetores-title" class="font-display font-extrabold text-2xl sm:text-3xl text-white mt-1">Os Macrosetores de Juazeiro do Norte</h2>
      </div>
      <p class="text-xs text-slate-400 max-w-md">Divisão contígua sem sobreposição (polígonos de Voronoi) cobrindo todos os colégios e bairros.</p>
    </div>

    <div class="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-5 gap-4" id="grid-macrosetores-cards">
      <!-- Renderizado via JS -->
    </div>
  </section>

  <!-- RODAPÉ EXECUTIVO -->
  <footer class="mt-auto py-8 px-6 border-t border-white/[0.06] text-center text-xs text-slate-500 max-w-7xl mx-auto w-full flex flex-wrap items-center justify-between gap-4">
    <div class="flex items-center gap-2">
      <span class="w-2 h-2 rounded-full bg-sky-400"></span>
      <span id="footer-city-info" class="text-slate-400 font-medium">Juazeiro do Norte (CE) &bull; Inteligência Eleitoral Oficial TRE-CE</span>
    </div>
    <div class="text-[11px] text-slate-500 font-mono">
      PLANEJAMENTO ESTRATÉGICO VEREADOR 2028 &bull; SCROLLTIDE CINEMATIC ARCHITECTURE
    </div>
  </footer>

  <!-- SCRIPT LEAFLET EMBUTIDO -->
  <script>
__LEAFLET_JS__
  </script>

  <!-- SCRIPT DA APLICAÇÃO -->
  <script>
    // DADOS INICIAIS EMBUTIDOS
    const CITIES_LIST = __CITIES_JSON__;
    let DATA = __DATA_JSON__;
    const loadedCitiesCache = {
      [String(DATA.cd_municipio)]: DATA
    };

    const CARTO_KEY = "__CARTO_KEY__";

    // ESTADO GLOBAL
    let map = null;
    let currentAno = 2024;
    let currentCargoView = 'pref'; // Em 2024: 'pref' | 'ver'. Em 2026: 'pres' | 'gov' | 'de' | 'df' | 'sen'
    let currentTerritorioMode = 'setores'; // 'setores' | 'bairros' | 'zonas' | 'none'
    let selectedColegio = null;
    let selectedTerritorio = null;
    let filtroEleitosVer = 'todos'; // 'todos' | 'eleitos'
    let filtroEleitosDe = 'todos';  // 'todos' | 'eleitos'
    let bancadaCargo2026 = 'de';    // 'de' | 'df' | 'sen'
    let bancadaApenasEleitos = true;
    let markersLayer = null;
    let regionsLayer = null;
    let markersMap = {};

    // CORES OFICIAIS DOS CANDIDATOS
    function getCandidateColor(num) {
      if (num === 20) return "#0284c7"; // Glêdson / Podemos (Azul Royal)
      if (num === 13) return "#dc2626"; // PT / Lula (Vermelho)
      if (num === 22) return "#16a34a"; // PL / Bolsonaro (Verde)
      if (num === 80) return "#be185d"; // UP (Rosa Escuro)
      if (num === 29) return "#b45309"; // PCO (Marrom)
      if (num === 40) return "#ea580c"; // PSB (Laranja)
      if (num === 44) return "#1d4ed8"; // União Brasil (Azul Escuro)
      if (num === 45) return "#2563eb"; // PSDB (Azul)
      if (num === 55) return "#0d9488"; // PSD (Teal)
      if (num === 12) return "#d97706"; // PDT (Âmbar)
      if (num === 15) return "#059669"; // MDB (Verde)
      if (num === 10) return "#0284c7"; // Republicanos (Azul)
      if (num === 11) return "#0284c7"; // PP (Azul Claro)
      if (num === 23) return "#db2777"; // Cidadania (Magenta)
      if (num === 36) return "#9333ea"; // AGIR (Roxo)
      if (num === 50) return "#ec4899"; // PSOL (Rosa)
      if (num === 70) return "#ca8a04"; // Avante (Amarelo)
      if (num === 27) return "#4f46e5"; // DC (Índigo)
      if (num === 25) return "#ca8a04"; // PRD (Amarelo Ouro)
      if (num === 14) return "#7c3aed"; // MISSÃO (Violeta)
      
      const prefix = parseInt(String(num).substring(0, 2), 10);
      switch(prefix) {
        case 13: return "#dc2626";
        case 22: return "#16a34a";
        case 23: return "#db2777";
        case 44: return "#1d4ed8";
        case 15: return "#059669";
        case 45: return "#2563eb";
        case 55: return "#0d9488";
        case 12: return "#d97706";
        case 40: return "#ea580c";
        case 36: return "#9333ea";
        case 10: return "#0284c7";
        case 11: return "#0284c7";
        case 70: return "#ca8a04";
        case 27: return "#4f46e5";
        case 25: return "#ca8a04";
        case 14: return "#7c3aed";
        case 50: return "#ec4899";
        default: return "#475569";
      }
    }

    // INICIALIZAÇÃO DO MAPA LEAFLET
    function initMap() {
      const defaultCenter = (DATA.center && DATA.center.length >= 2) 
        ? DATA.center.slice(0, 2) 
        : [-7.215, -39.315];
      const defaultZoom = (DATA.center && DATA.center.length >= 3) ? DATA.center[2] : 13;

      map = L.map('map', {
        center: defaultCenter,
        zoom: defaultZoom,
        zoomControl: true,
        attributionControl: true
      });

      const darkLayer = L.tileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/dark_all/{z}/{x}/{y}.png?key=' + CARTO_KEY, {
        maxZoom: 20,
        subdomains: 'abcd',
        attribution: '&copy; CARTO &copy; OpenStreetMap'
      }).addTo(map);

      const voyagerLayer = L.tileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}.png?key=' + CARTO_KEY, {
        maxZoom: 20,
        subdomains: 'abcd',
        attribution: '&copy; CARTO &copy; OpenStreetMap'
      });

      const positronLayer = L.tileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/light_all/{z}/{x}/{y}.png?key=' + CARTO_KEY, {
        maxZoom: 20,
        subdomains: 'abcd',
        attribution: '&copy; CARTO &copy; OpenStreetMap'
      });

      const osmLayer = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 19,
        subdomains: 'abc',
        attribution: '&copy; OpenStreetMap'
      });

      const baseMaps = {
        "🌙 Modo Escuro (CARTO)": darkLayer,
        "🗺️ Colorido (CARTO Voyager)": voyagerLayer,
        "☀️ Modo Claro (CARTO Positron)": positronLayer,
        "🌍 OpenStreetMap": osmLayer
      };
      L.control.layers(baseMaps, null, { position: 'topright' }).addTo(map);

      regionsLayer = L.layerGroup().addTo(map);
      markersLayer = L.layerGroup().addTo(map);

      map.on('click', () => {
        desmarcarTudo();
      });

      applyCityData(DATA);

      setTimeout(() => {
        if (map) map.invalidateSize();
      }, 250);
    }

    // TROCA E APLICAÇÃO DE DADOS DE UM MUNICÍPIO
    async function switchCity(cd) {
      cd = String(cd);
      if (String(DATA.cd_municipio) === cd) return;

      const overlay = document.getElementById('city-loading-overlay');
      const title = document.getElementById('loading-city-title');
      const targetCity = CITIES_LIST.find(c => String(c.cd) === cd);
      if (title && targetCity) {
        title.textContent = `Carregando ${targetCity.nome}...`;
      }
      if (overlay) {
        overlay.classList.remove('opacity-0', 'pointer-events-none');
      }

      try {
        let cityData;
        if (loadedCitiesCache[cd]) {
          cityData = loadedCitiesCache[cd];
        } else {
          const resp = await fetch(`./data/${cd}_rich.json`);
          if (!resp.ok) throw new Error("Erro HTTP " + resp.status);
          cityData = await resp.json();
          loadedCitiesCache[cd] = cityData;
        }

        DATA = cityData;
        window.location.hash = '#' + cd;
        applyCityData(DATA);
      } catch (err) {
        console.error("Erro ao carregar cidade:", err);
        alert("Não foi possível carregar os dados deste município.");
      } finally {
        if (overlay) {
          overlay.classList.add('opacity-0', 'pointer-events-none');
        }
        hideCityDropdown();
      }
    }

    function applyCityData(d) {
      const nome = d.nm_municipio || "Município";
      const totalEleitores = (d.tot_eleitores || 0).toLocaleString('pt-BR');
      const totalSecoes = d.tot_secoes || 0;
      const totalColegios = (d.colegios || []).length;
      const totalBairros = (d.ranking_bairros || []).length;
      const totalMacrosetores = (d.territorios_setores && d.territorios_setores.features) ? d.territorios_setores.features.length : 0;

      // 1. Títulos e Navegação
      document.title = `${nome} • Inteligência Eleitoral 2028`;
      const navCity = document.getElementById('nav-city-name');
      if (navCity) navCity.textContent = nome;

      const brandAvatar = document.getElementById('brand-avatar');
      if (brandAvatar) {
        const initials = nome.split(' ').map(w => w[0]).join('').substring(0, 3).toUpperCase();
        brandAvatar.firstChild.textContent = initials;
      }

      const navBairros = document.getElementById('nav-link-bairros');
      if (navBairros) navBairros.textContent = `🏘️ ${totalBairros} Bairros`;

      const navMacro = document.getElementById('nav-link-macrosetores');
      if (navMacro) navMacro.textContent = `📍 ${totalMacrosetores} Macrosetores`;

      // 2. Hero Section
      const heroCity = document.getElementById('hero-city-name');
      if (heroCity) heroCity.textContent = nome + '.';

      const heroDesc = document.getElementById('hero-desc-text');
      if (heroDesc) {
        heroDesc.innerHTML = `Plataforma analítica geoespacial para planejamento de mandato e campanha eleitoral em <strong class="text-white font-semibold">${nome}</strong>. Analise a votação por colégio eleitoral, pelos <strong class="text-white font-semibold">${totalBairros} bairros</strong> e pelas macrozonas estratégicas.`;
      }

      const heroEyebrow = document.getElementById('hero-eyebrow-text');
      if (heroEyebrow) {
        heroEyebrow.textContent = `BASE OFICIAL TRE-CE • ${totalSecoes} SEÇÕES • ${totalColegios} COLÉGIOS • ${totalBairros} BAIRROS MAPEADOS`;
      }

      // 3. Telemetria HUD
      const kpiEl = document.getElementById('kpi-eleitores-val');
      if (kpiEl) kpiEl.textContent = totalEleitores;

      const kpiSec = document.getElementById('kpi-secoes-val');
      if (kpiSec) kpiSec.innerHTML = `${totalSecoes} <span class="text-sm font-normal text-slate-400">seções</span>`;

      const kpiCol = document.getElementById('kpi-colegios-sub');
      if (kpiCol) kpiCol.textContent = `${totalColegios} locais de votação ativos`;

      const kpiBairrosBadge = document.getElementById('kpi-bairros-badge');
      if (kpiBairrosBadge) kpiBairrosBadge.textContent = `${totalBairros} Bairros`;

      // Prefeito 2024 Vencedor
      const prefWinner = (d.geral_2024 && d.geral_2024.pref && d.geral_2024.pref.length > 0) ? d.geral_2024.pref[0] : null;
      const totalPrefVotos = (d.geral_2024 && d.geral_2024.pref) ? d.geral_2024.pref.reduce((a, b) => a + b[2], 0) : 1;
      if (prefWinner) {
        const [pNum, pNome, pVotos] = prefWinner;
        const pPct = ((pVotos / (totalPrefVotos || 1)) * 100).toFixed(1);
        document.getElementById('kpi-pref-nome').textContent = pNome.split('(')[0].split('–')[0].trim();
        document.getElementById('kpi-pref-pct').textContent = `${pPct}%`;
        document.getElementById('kpi-pref-sub').textContent = `${pVotos.toLocaleString('pt-BR')} votos apurados`;
      }

      // Presidente 2026 Líder
      const presWinner = (d.geral_2026 && d.geral_2026.p2 && d.geral_2026.p2.length > 0) ? d.geral_2026.p2[0] : null;
      const totalPresVotos = (d.geral_2026 && d.geral_2026.p2) ? d.geral_2026.p2.reduce((a, b) => a + b[2], 0) : 1;
      if (presWinner) {
        const [prNum, prNome, prVotos] = presWinner;
        const prPct = ((prVotos / (totalPresVotos || 1)) * 100).toFixed(1);
        document.getElementById('kpi-pres-title').textContent = "Presidente (2026)";
        document.getElementById('kpi-pres-nome').textContent = prNome.split('(')[0].split('–')[0].trim();
        document.getElementById('kpi-pres-pct').textContent = `${prPct}%`;
        document.getElementById('kpi-pres-sub').textContent = `${prVotos.toLocaleString('pt-BR')} votos na cidade`;
      }

      // 4. Seções Headings
      const bSecTitle = document.getElementById('bairros-section-title');
      if (bSecTitle) bSecTitle.textContent = `Os ${totalBairros} Bairros de ${nome}`;

      const bSecBadge = document.getElementById('bairros-counter-badge');
      if (bSecBadge) bSecBadge.textContent = `${totalBairros} BAIRROS`;

      const bSecDesc = document.getElementById('bairros-section-desc');
      if (bSecDesc) bSecDesc.textContent = `Ranking de densidade eleitoral, total de seções e liderança de votos por bairro no município de ${nome}.`;

      const dSecTitle = document.getElementById('duelo-section-title');
      if (dSecTitle) dSecTitle.textContent = `O Duelo pelo Poder em ${nome}`;

      const mSecTitle = document.getElementById('macrosetores-title');
      if (mSecTitle) mSecTitle.textContent = `Os ${totalMacrosetores} Macrosetores de ${nome}`;

      const footerInfo = document.getElementById('footer-city-info');
      if (footerInfo) footerInfo.innerHTML = `${nome} (CE) &bull; Inteligência Eleitoral Oficial TRE-CE &bull; Base ${totalSecoes} seções`;

      // 5. Renderizar Camadas e Grids
      updateCargoButtonsUI();
      desmarcarTudo();

      if (map && d.center && d.center.length >= 2) {
        const zoom = d.center.length >= 3 ? d.center[2] : 13;
        map.flyTo(d.center.slice(0, 2), zoom, { duration: 1.2 });
      }

      renderTerritorioLayer();
      renderMapMarkers();
      renderGrid34Bairros();
      renderDueloExecutivo();
      renderBancadaEleita();
      renderMacrosetoresCards();
    }

    // CAMADA TERRITORIAL (VORONOI)
    function renderTerritorioLayer() {
      if (!regionsLayer) return;
      regionsLayer.clearLayers();

      if (currentTerritorioMode === 'none') {
        updateLegendUI();
        return;
      }

      let geoData;
      if (currentTerritorioMode === 'bairros') {
        geoData = DATA.territorios_bairros;
      } else if (currentTerritorioMode === 'zonas') {
        geoData = DATA.territorios_tre;
      } else {
        geoData = DATA.territorios_setores;
      }

      if (!geoData || !geoData.features || geoData.features.length === 0) {
        updateLegendUI();
        return;
      }

      L.geoJSON(geoData, {
        style: function(feature) {
          const p = feature.properties;
          const isSelected = selectedTerritorio && selectedTerritorio.nome === p.nome;
          const isBairro = p.tipo === 'bairro';
          return {
            color: isSelected ? '#ffffff' : (p.cor || '#38bdf8'),
            weight: isSelected ? 3.5 : (isBairro ? 1.5 : 2),
            opacity: isSelected ? 1 : 0.85,
            fillColor: p.cor || '#38bdf8',
            fillOpacity: isSelected ? 0.35 : (isBairro ? 0.18 : 0.14)
          };
        },
        onEachFeature: function(feature, layer) {
          const p = feature.properties;
          const isBairro = p.tipo === 'bairro';
          const titulo = p.nome;

          layer.bindTooltip(`
            <div style="font-family:'Plus Jakarta Sans',sans-serif;font-size:12px;line-height:1.4;">
              <strong style="color:#ffffff;font-size:13px;font-family:'Space Grotesk',sans-serif;">${titulo}</strong><br>
              <span style="color:#94a3b8;">${p.qtd_colegios} colégios &bull; ${(p.eleitores || 0).toLocaleString('pt-BR')} eleitores</span><br>
              <span style="color:#38bdf8;font-weight:700;">👆 Toque para ver o apanhado consolidado</span>
            </div>
          `, { sticky: true, className: 'custom-tooltip' });

          layer.on('mouseover', function() {
            if (!selectedTerritorio || selectedTerritorio.nome !== p.nome) {
              layer.setStyle({ weight: 3, fillOpacity: 0.28 });
            }
          });
          layer.on('mouseout', function() {
            if (!selectedTerritorio || selectedTerritorio.nome !== p.nome) {
              layer.setStyle({ weight: isBairro ? 1.5 : 2, fillOpacity: isBairro ? 0.18 : 0.14 });
            }
          });

          layer.on('click', function(e) {
            L.DomEvent.stopPropagation(e);
            selecionarTerritorio(p);
          });

          if (p.center && p.center[0] && p.center[1]) {
            let labelText = p.nome.replace('Eleitoral (TRE-CE)', '').replace('Bairro ', '').trim();
            const isSelected = selectedTerritorio && selectedTerritorio.nome === p.nome;
            const labelIcon = L.divIcon({
              className: 'regiao-label',
              html: `<div class="regiao-label-tag ${isSelected ? 'selected' : ''}" style="color: ${p.cor}; border-color: ${isSelected ? '#ffffff' : p.cor}; cursor: pointer; font-size: ${isBairro ? '10px' : '11px'}; padding: ${isBairro ? '2px 8px' : '4px 12px'};">${labelText}</div>`,
              iconSize: [140, 24],
              iconAnchor: [70, 12]
            });
            const markerLabel = L.marker(p.center, { icon: labelIcon });
            markerLabel.on('click', function(e) {
              L.DomEvent.stopPropagation(e);
              selecionarTerritorio(p);
            });
            markerLabel.addTo(regionsLayer);
          }
        }
      }).addTo(regionsLayer);

      updateLegendUI();
    }

    function setTerritorioMode(mode) {
      currentTerritorioMode = mode;
      const activeClass = "px-2.5 py-1 rounded-lg text-xs font-bold bg-sky-500/20 text-sky-300 border border-sky-400/35 transition";
      const inactiveClass = "px-2.5 py-1 rounded-lg text-xs font-medium text-slate-400 hover:text-white transition";

      document.getElementById('btn-mode-setores').className = mode === 'setores' ? activeClass : inactiveClass;
      document.getElementById('btn-mode-bairros').className = mode === 'bairros' ? activeClass : inactiveClass;
      document.getElementById('btn-mode-zonas').className = mode === 'zonas' ? activeClass : inactiveClass;
      document.getElementById('btn-mode-none').className = mode === 'none' ? activeClass : inactiveClass;

      if (selectedTerritorio) {
        selectedTerritorio = null;
        desmarcarTudo();
      } else {
        renderTerritorioLayer();
      }
    }

    function updateLegendUI() {
      const legendTitle = document.getElementById('map-legend-title');
      const legendContent = document.getElementById('map-legend-content');
      if (!legendTitle || !legendContent) return;

      if (currentTerritorioMode === 'bairros') {
        const bCount = (DATA.ranking_bairros || []).length;
        legendTitle.textContent = `${bCount} Bairros Territoriais`;
        legendContent.innerHTML = `
          <div class="text-[11px] text-slate-300">
            Exibindo a divisão territorial por bairros contíguos de ${DATA.nm_municipio}.
          </div>
          <div class="border-t border-white/[0.08] pt-1.5 mt-1 text-[10px] text-emerald-300 font-semibold">
            Toque em qualquer bairro para abrir o dossiê local
          </div>
        `;
      } else if (currentTerritorioMode === 'setores') {
        const setores = (DATA.territorios_setores && DATA.territorios_setores.features) ? DATA.territorios_setores.features : [];
        legendTitle.textContent = `${setores.length} Macrosetores`;
        
        let itemsHtml = setores.map(f => `
          <span class="flex items-center gap-1.5 truncate">
            <span class="w-2.5 h-2.5 rounded-full inline-block shrink-0" style="background: ${f.properties.cor}; box-shadow: 0 0 6px ${f.properties.cor}"></span>
            <span class="truncate">${f.properties.nome}</span>
          </span>
        `).join('');

        legendContent.innerHTML = `
          <div class="grid grid-cols-2 gap-x-2 gap-y-1 text-[11px]">
            ${itemsHtml}
          </div>
          <div class="border-t border-white/[0.08] pt-1.5 mt-1 text-[10px] text-sky-300 font-semibold">
            Toque em um macrosetor para ver o apanhado geral
          </div>
        `;
      } else if (currentTerritorioMode === 'zonas') {
        const zonas = (DATA.territorios_tre && DATA.territorios_tre.features) ? DATA.territorios_tre.features : [];
        legendTitle.textContent = `Zonas Eleitorais (${zonas.length} Zonas)`;
        legendContent.innerHTML = `
          <div class="text-[11px] text-slate-300">
            Divisão oficial das Zonas do TRE-CE no município.
          </div>
          <div class="border-t border-white/[0.08] pt-1.5 mt-1 text-[10px] text-purple-300 font-semibold">
            Toque em uma zona para ver o apanhado
          </div>
        `;
      } else {
        legendTitle.textContent = "Camada de Território Oculta";
        legendContent.innerHTML = `
          <div class="text-[11px] text-slate-400">
            Exibindo apenas os colégios eleitorais.
          </div>
          <div class="border-t border-white/[0.08] pt-1.5 mt-1 text-[10px] text-sky-300 font-semibold">
            Bolinhas = Número do líder no colégio
          </div>
        `;
      }
    }

    // RADAR BEACONS: MARCADORES DOS COLÉGIOS
    function renderMapMarkers() {
      if (!markersLayer) return;
      markersLayer.clearLayers();
      markersMap = {};

      (DATA.colegios || []).forEach(col => {
        let topItem = null;
        let cargoLabel = "Líder na escola";

        if (currentAno === 2024) {
          if (currentCargoView === 'ver') {
            topItem = col.top_ver_24 || (col.v24.ver ? col.v24.ver[0] : null);
            cargoLabel = "Vereador mais votado";
          } else {
            topItem = col.top_pref_24 || (col.v24.pref ? col.v24.pref[0] : null);
            cargoLabel = "Prefeito mais votado";
          }
        } else {
          if (currentCargoView === 'pres') {
            topItem = col.top_pres_26 || (col.v26 && col.v26.p2 ? col.v26.p2[0] : null);
            cargoLabel = "Presidente mais votado";
          } else if (currentCargoView === 'gov') {
            topItem = col.top_gov_26 || (col.v26 && col.v26.gov ? col.v26.gov[0] : null);
            cargoLabel = "Governador mais votado";
          } else if (currentCargoView === 'de') {
            topItem = (col.v26 && col.v26.de) ? col.v26.de[0] : null;
            cargoLabel = "Dep. Estadual mais votado";
          } else if (currentCargoView === 'df') {
            topItem = (col.v26 && col.v26.df) ? col.v26.df[0] : null;
            cargoLabel = "Dep. Federal mais votado";
          } else {
            topItem = (col.v26 && col.v26.sen) ? col.v26.sen[0] : null;
            cargoLabel = "Senador mais votado";
          }
        }

        const num = topItem ? topItem[0] : '--';
        const candNome = topItem ? topItem[1] : 'Sem votos';
        const votos = topItem ? topItem[2] : 0;
        const cor = getCandidateColor(num);

        const isSelected = selectedColegio && selectedColegio.k === col.k;
        const numStr = String(num);

        let width = 32;
        let height = 32;
        let radius = 9999;
        let fontSize = 12;

        if (numStr.length >= 5) {
          width = 52;
          height = 24;
          radius = 12;
          fontSize = 9.5;
        } else if (numStr.length === 4) {
          width = 44;
          height = 24;
          radius = 12;
          fontSize = 10.5;
        } else if (numStr.length === 3) {
          width = 38;
          height = 28;
          radius = 14;
          fontSize = 11;
        }

        const badgeHtml = `
          <div class="colegio-marker-container" style="width: ${width}px; height: ${height}px;">
            <div class="beacon-pulse" style="background: ${cor};"></div>
            <div class="colegio-badge ${isSelected ? 'selected' : ''}" style="
              width: ${width}px; 
              height: ${height}px; 
              border-radius: ${radius}px; 
              background: ${cor};
              font-size: ${fontSize}px;
            ">
              ${num}
            </div>
          </div>
        `;

        const icon = L.divIcon({
          className: 'custom-colegio-marker',
          html: badgeHtml,
          iconSize: [width, height],
          iconAnchor: [width / 2, height / 2]
        });

        if (col.lat && col.lon) {
          const marker = L.marker([col.lat, col.lon], { icon: icon, zIndexOffset: isSelected ? 1000 : 100 });
          
          marker.bindTooltip(`
            <div style="font-family:'Plus Jakarta Sans',sans-serif;font-size:12px;line-height:1.4;">
              <strong style="color:#ffffff;font-size:13px;font-family:'Space Grotesk',sans-serif;">${col.nm}</strong><br>
              <span style="color:#94a3b8;">${col.b} &bull; Zona ${col.z} &bull; ${col.sec} seções</span><br>
              <div style="margin-top:4px;padding-top:4px;border-top:1px solid rgba(255,255,255,0.1);">
                <span style="color:${cor};font-weight:700;">${cargoLabel}: Nº ${num} (${candNome.split('–')[0].trim()})</span><br>
                <span style="color:#e2e8f0;font-family:'JetBrains Mono',monospace;">${votos.toLocaleString('pt-BR')} votos apurados</span>
              </div>
              <span style="color:#38bdf8;font-size:10px;font-weight:600;display:block;margin-top:2px;">Toque para abrir boletim completo</span>
            </div>
          `, { sticky: true, className: 'custom-tooltip' });

          marker.on('click', function(e) {
            L.DomEvent.stopPropagation(e);
            selecionarColegio(col.k);
          });

          marker.addTo(markersLayer);
          markersMap[col.k] = marker;
        }
      });
    }

    function resetMapView() {
      desmarcarTudo();
      if (map && DATA.center && DATA.center.length >= 2) {
        const zoom = DATA.center.length >= 3 ? DATA.center[2] : 13;
        map.flyTo(DATA.center.slice(0, 2), zoom, { duration: 1.2 });
      }
    }

    // ALTERNADORES DE ANO E CARGO
    function setAno(ano) {
      currentAno = ano;
      const btn24 = document.getElementById('btn-ano-2024');
      const btn26 = document.getElementById('btn-ano-2026');

      const activeClass = "px-3.5 py-1.5 rounded-lg text-xs font-bold transition-all bg-gradient-to-r from-sky-500/25 to-indigo-500/25 text-white border border-sky-400/35 shadow-[0_0_15px_rgba(56,189,248,0.25)]";
      const inactiveClass = "px-3.5 py-1.5 rounded-lg text-xs font-medium transition-all text-slate-400 hover:text-white hover:bg-white/[0.04]";

      if (ano === 2024) {
        btn24.className = activeClass;
        btn26.className = inactiveClass;
        currentCargoView = 'pref';
        document.getElementById('boletim-2024-container').classList.remove('hidden');
        document.getElementById('boletim-2026-container').classList.add('hidden');
      } else {
        btn24.className = inactiveClass;
        btn26.className = activeClass;
        currentCargoView = 'pres';
        document.getElementById('boletim-2024-container').classList.add('hidden');
        document.getElementById('boletim-2026-container').classList.remove('hidden');
      }

      updateCargoButtonsUI();
      renderMapMarkers();
      renderBoletim();
      renderBancadaEleita();
    }

    function setCargoView(cargo) {
      currentCargoView = cargo;
      updateCargoButtonsUI();
      renderMapMarkers();
    }

    function updateCargoButtonsUI() {
      const container = document.getElementById('cargo-selector-group');
      if (!container) return;
      container.innerHTML = '';

      const activeBtn = "px-3 py-1 rounded-lg text-xs font-bold bg-white text-slate-950 shadow-md transition";
      const inactiveBtn = "px-3 py-1 rounded-lg text-xs font-medium text-slate-300 hover:text-white transition";

      if (currentAno === 2024) {
        const btnPref = document.createElement('button');
        btnPref.className = currentCargoView === 'pref' ? activeBtn : inactiveBtn;
        btnPref.textContent = "Prefeito";
        btnPref.onclick = () => setCargoView('pref');

        const btnVer = document.createElement('button');
        btnVer.className = currentCargoView === 'ver' ? activeBtn : inactiveBtn;
        btnVer.textContent = "Vereador";
        btnVer.onclick = () => setCargoView('ver');

        container.appendChild(btnPref);
        container.appendChild(btnVer);
      } else {
        const btnPres = document.createElement('button');
        btnPres.className = currentCargoView === 'pres' ? activeBtn : inactiveBtn;
        btnPres.textContent = "Presidente";
        btnPres.onclick = () => setCargoView('pres');

        const btnGov = document.createElement('button');
        btnGov.className = currentCargoView === 'gov' ? activeBtn : inactiveBtn;
        btnGov.textContent = "Governador";
        btnGov.onclick = () => setCargoView('gov');

        const btnDe = document.createElement('button');
        btnDe.className = currentCargoView === 'de' ? activeBtn : inactiveBtn;
        btnDe.textContent = "Dep. Estadual";
        btnDe.onclick = () => setCargoView('de');

        const btnDf = document.createElement('button');
        btnDf.className = currentCargoView === 'df' ? activeBtn : inactiveBtn;
        btnDf.textContent = "Dep. Federal";
        btnDf.onclick = () => setCargoView('df');

        const btnSen = document.createElement('button');
        btnSen.className = currentCargoView === 'sen' ? activeBtn : inactiveBtn;
        btnSen.textContent = "Senador";
        btnSen.onclick = () => setCargoView('sen');

        container.appendChild(btnPres);
        container.appendChild(btnGov);
        container.appendChild(btnDe);
        container.appendChild(btnDf);
        container.appendChild(btnSen);
      }
    }

    function setFiltroEleitos(cargo, modo) {
      const activeFilter = "px-2.5 py-0.5 rounded font-bold bg-emerald-600/30 text-emerald-200 border border-emerald-500/40 transition text-[10px]";
      const inactiveFilter = "px-2.5 py-0.5 rounded font-medium text-slate-400 hover:text-white transition text-[10px]";

      if (cargo === 'ver') {
        filtroEleitosVer = modo;
        const bTodos = document.getElementById('btn-filter-ver-todos');
        const bEleitos = document.getElementById('btn-filter-ver-eleitos');
        if (bTodos) bTodos.className = modo === 'todos' ? activeFilter : inactiveFilter;
        if (bEleitos) bEleitos.className = modo === 'eleitos' ? activeFilter : inactiveFilter;
        renderBoletim2024();
      } else if (cargo === 'de') {
        filtroEleitosDe = modo;
        const bTodos = document.getElementById('btn-filter-de-todos');
        const bEleitos = document.getElementById('btn-filter-de-eleitos');
        if (bTodos) bTodos.className = modo === 'todos' ? activeFilter : inactiveFilter;
        if (bEleitos) bEleitos.className = modo === 'eleitos' ? activeFilter : inactiveFilter;
        renderBoletim2026();
      }
    }

    function onBuscaColegio(termo) {
      termo = (termo || '').toUpperCase();
      if (!termo) {
        renderMapMarkers();
        return;
      }
      
      const bairroMatch = (DATA.ranking_bairros || []).find(b => b.nome.toUpperCase().includes(termo));
      if (bairroMatch) {
        focarBairroNoMapa(bairroMatch.nome);
        return;
      }

      const match = (DATA.colegios || []).find(c => c.nm.toUpperCase().includes(termo) || c.b.toUpperCase().includes(termo));
      if (match) {
        selecionarColegio(match.k);
        if (map && match.lat && match.lon) map.flyTo([match.lat, match.lon], 16, { duration: 1.2 });
      }
    }

    // SELEÇÃO DE TERRITÓRIO (MACROSETOR OU BAIRRO)
    function selecionarTerritorio(props) {
      selectedTerritorio = props;
      selectedColegio = null;

      let tipoLabel = 'Macrosetor Territorial';
      if (props.tipo === 'bairro') tipoLabel = `Bairro Oficial (${DATA.nm_municipio})`;
      else if (props.tipo === 'zona_tre') tipoLabel = 'Zona Eleitoral (TRE-CE)';

      const cor = props.cor || '#38bdf8';

      const badgeTipo = document.getElementById('badge-tipo');
      if (badgeTipo) {
        badgeTipo.textContent = tipoLabel;
        badgeTipo.style.background = cor + '25';
        badgeTipo.style.color = cor;
        badgeTipo.style.borderColor = cor + '55';
        badgeTipo.style.boxShadow = '0 0 12px ' + cor + '33';
      }

      const badgeZona = document.getElementById('badge-zona');
      if (badgeZona) badgeZona.textContent = (props.qtd_colegios || 0) + " Colégios Mapeados";

      const localNome = document.getElementById('local-nome');
      if (localNome) localNome.textContent = props.nome;
      
      let bairrosStr;
      if (props.tipo === 'bairro') {
        bairrosStr = `Região: ${props.macrosetor || 'Geral'} • Abrangência de ${props.qtd_colegios || 0} colégio(s)`;
      } else {
        bairrosStr = props.bairros && props.bairros.length > 0 
          ? "Bairros: " + props.bairros.join(', ')
          : "Área de abrangência distrital e rural";
      }

      const localBairro = document.getElementById('local-bairro');
      if (localBairro) localBairro.textContent = bairrosStr;

      const localEndereco = document.getElementById('local-endereco');
      if (localEndereco) localEndereco.textContent = "Apanhado consolidado da região • Toque em um colégio para detalhar a escola";
      
      const localEleitores = document.getElementById('local-eleitores');
      if (localEleitores) localEleitores.textContent = (props.eleitores || 0).toLocaleString('pt-BR');

      const localSecoes = document.getElementById('local-secoes');
      if (localSecoes) localSecoes.textContent = (props.secoes || 0) + " seções ativas";

      const btnVoltar = document.getElementById('btn-voltar-cidade');
      if (btnVoltar) btnVoltar.classList.remove('hidden');

      renderTerritorioLayer();
      renderMapMarkers();
      renderBoletim();
    }

    function focarSetorNoMapa(nomeSetor) {
      setTerritorioMode('setores');
      const match = (DATA.territorios_setores && DATA.territorios_setores.features) 
        ? DATA.territorios_setores.features.find(f => f.properties.nome === nomeSetor)
        : null;
      if (match) {
        selecionarTerritorio(match.properties);
        document.getElementById('mapa').scrollIntoView({ behavior: 'smooth' });
        if (match.properties.center && map) {
          map.flyTo(match.properties.center, 14, { duration: 1.2 });
        }
      }
    }

    function focarBairroNoMapa(nomeBairro) {
      setTerritorioMode('bairros');
      const match = (DATA.territorios_bairros && DATA.territorios_bairros.features)
        ? DATA.territorios_bairros.features.find(f => (f.properties.bairro_puro || f.properties.nome).toUpperCase() === nomeBairro.toUpperCase() || f.properties.nome.toUpperCase().includes(nomeBairro.toUpperCase()))
        : null;
      if (match) {
        selecionarTerritorio(match.properties);
        document.getElementById('mapa').scrollIntoView({ behavior: 'smooth' });
        if (match.properties.center && map) {
          map.flyTo(match.properties.center, 15, { duration: 1.2 });
        }
      }
    }

    // SELEÇÃO DE COLÉGIO INDIVIDUAL
    function selecionarColegio(key) {
      const col = (DATA.colegios || []).find(c => c.k === key);
      if (!col) return;
      selectedColegio = col;
      selectedTerritorio = null;

      const badgeTipo = document.getElementById('badge-tipo');
      if (badgeTipo) {
        badgeTipo.textContent = "Unidade Escolar Selecionada";
        badgeTipo.style.background = "rgba(168, 85, 247, 0.18)";
        badgeTipo.style.color = "#c084fc";
        badgeTipo.style.borderColor = "rgba(168, 85, 247, 0.4)";
        badgeTipo.style.boxShadow = "0 0 12px rgba(168, 85, 247, 0.25)";
      }

      const badgeZona = document.getElementById('badge-zona');
      if (badgeZona) badgeZona.textContent = "Zona " + col.z;

      const localNome = document.getElementById('local-nome');
      if (localNome) localNome.textContent = col.nm;

      const localBairro = document.getElementById('local-bairro');
      if (localBairro) localBairro.textContent = col.b + " • " + col.reg;

      const localEndereco = document.getElementById('local-endereco');
      if (localEndereco) localEndereco.textContent = col.end || "Endereço cadastrado na base oficial";

      const localEleitores = document.getElementById('local-eleitores');
      if (localEleitores) localEleitores.textContent = (col.el || 0).toLocaleString('pt-BR');

      const localSecoes = document.getElementById('local-secoes');
      if (localSecoes) localSecoes.textContent = col.sec + " seções ativas";

      const btnVoltar = document.getElementById('btn-voltar-cidade');
      if (btnVoltar) btnVoltar.classList.remove('hidden');

      renderTerritorioLayer();
      renderMapMarkers();
      renderBoletim();
    }

    function desmarcarTudo() {
      selectedColegio = null;
      selectedTerritorio = null;

      const badgeTipo = document.getElementById('badge-tipo');
      if (badgeTipo) {
        badgeTipo.textContent = "Visão Geral Consolidada";
        badgeTipo.style.background = "rgba(56, 189, 248, 0.15)";
        badgeTipo.style.color = "#38bdf8";
        badgeTipo.style.borderColor = "rgba(56, 189, 248, 0.3)";
        badgeTipo.style.boxShadow = "0 0 12px rgba(56, 189, 248, 0.2)";
      }

      const badgeZona = document.getElementById('badge-zona');
      if (badgeZona) badgeZona.textContent = DATA.nm_municipio || "Ceará";

      const totalCols = (DATA.colegios || []).length;
      const totalBairros = (DATA.ranking_bairros || []).length;

      const localNome = document.getElementById('local-nome');
      if (localNome) localNome.textContent = `Resultado Geral da Cidade (${totalCols} Colégios)`;

      const localBairro = document.getElementById('local-bairro');
      if (localBairro) localBairro.textContent = `Todos os ${totalBairros} Bairros Mapeados`;

      const localEndereco = document.getElementById('local-endereco');
      if (localEndereco) localEndereco.textContent = "Toque em qualquer setor no mapa para ver seu apanhado geral ou em uma escola para abrir seu boletim";

      const localEleitores = document.getElementById('local-eleitores');
      if (localEleitores) localEleitores.textContent = (DATA.tot_eleitores || 0).toLocaleString('pt-BR');

      const localSecoes = document.getElementById('local-secoes');
      if (localSecoes) localSecoes.textContent = (DATA.tot_secoes || 0) + " seções ativas";

      const btnVoltar = document.getElementById('btn-voltar-cidade');
      if (btnVoltar) btnVoltar.classList.add('hidden');

      renderTerritorioLayer();
      renderMapMarkers();
      renderBoletim();
    }

    // RENDERIZAR DOSSIÊ (BOLETIM 2024 & 2026)
    function renderBoletim() {
      if (currentAno === 2024) {
        renderBoletim2024();
      } else {
        renderBoletim2026();
      }
    }

    function renderBoletim2024() {
      let prefData = [];
      let verData = [];

      if (selectedColegio) {
        prefData = selectedColegio.v24.pref || [];
        verData = selectedColegio.v24.ver || [];
      } else if (selectedTerritorio) {
        prefData = (selectedTerritorio.v24 && selectedTerritorio.v24.pref) ? selectedTerritorio.v24.pref : [];
        verData = (selectedTerritorio.v24 && selectedTerritorio.v24.ver) ? selectedTerritorio.v24.ver : [];
      } else {
        prefData = (DATA.geral_2024 && DATA.geral_2024.pref) ? DATA.geral_2024.pref : [];
        verData = (DATA.geral_2024 && DATA.geral_2024.ver) ? DATA.geral_2024.ver : [];
      }

      const top2Container = document.getElementById('pref-top2-cards');
      const outrosContainer = document.getElementById('pref-outros-list');
      if (!top2Container || !outrosContainer) return;
      top2Container.innerHTML = '';
      outrosContainer.innerHTML = '';

      const totalVotosPref = prefData.reduce((acc, cur) => acc + cur[2], 0) || 1;
      const candsPrincipais = prefData.slice(0, 2);

      candsPrincipais.forEach((cand, idx) => {
        const [num, nome, votos] = cand;
        const pct = ((votos / totalVotosPref) * 100).toFixed(1);
        const cor = getCandidateColor(num);

        const card = document.createElement('div');
        card.className = "p-3.5 rounded-xl border border-white/[0.1] bg-slate-900/60 backdrop-blur-md flex flex-col justify-between transition-all duration-300 shadow-lg";
        card.innerHTML = `
          <div>
            <div class="flex items-center justify-between mb-2">
              <span class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold border" style="color: ${cor}; border-color: ${cor}55; background: ${cor}20">
                Nº ${num}
              </span>
              <span class="text-xs font-mono font-bold text-white tracking-wider">${pct}%</span>
            </div>
            <div class="font-display font-bold text-white text-xs truncate" title="${nome}">${nome}</div>
          </div>
          <div class="mt-3 pt-2 border-t border-white/[0.06]">
            <div class="flex items-baseline justify-between mb-1.5">
              <span class="text-[10px] text-slate-400 uppercase tracking-wider font-medium">Votos na Região</span>
              <span class="text-sm font-mono font-extrabold" style="color: ${cor}">${votos.toLocaleString('pt-BR')}</span>
            </div>
            <div class="w-full bg-white/[0.06] rounded-full h-1.5 overflow-hidden">
              <div class="h-full rounded-full transition-all duration-500" style="background: ${cor}; width: ${pct}%"></div>
            </div>
          </div>
        `;
        top2Container.appendChild(card);
      });

      // Outros candidatos
      prefData.slice(2).forEach(cand => {
        const [num, nome, votos] = cand;
        const pct = ((votos / totalVotosPref) * 100).toFixed(1);
        const el = document.createElement('div');
        el.className = "flex items-center justify-between bg-black/30 p-2 rounded-lg border border-white/[0.06]";
        el.innerHTML = `
          <div class="truncate pr-2">
            <span class="text-slate-400 font-mono font-bold mr-1.5">${num}</span>
            <span class="text-slate-300 text-[11px] font-medium">${nome}</span>
          </div>
          <div class="text-right shrink-0 font-mono">
            <span class="font-bold text-white">${votos.toLocaleString('pt-BR')}</span>
            <span class="text-[10px] text-slate-400 ml-1">(${pct}%)</span>
          </div>
        `;
        outrosContainer.appendChild(el);
      });

      // VEREADORES
      const verList = document.getElementById('ver-list');
      if (!verList) return;
      verList.innerHTML = '';
      
      const eleitosSet = DATA.eleitos_ver || [];
      let verListToShow = verData;
      if (filtroEleitosVer === 'eleitos') {
        verListToShow = verData.filter(c => eleitosSet.includes(c[0]));
      }

      const escopoTxt = selectedColegio ? "na escola" : (selectedTerritorio ? "na região" : "na cidade");
      const filtroTxt = filtroEleitosVer === 'eleitos' ? "eleitos " : "candidatos ";
      const badgeTotal = document.getElementById('badge-ver-total');
      if (badgeTotal) badgeTotal.textContent = verListToShow.length + " " + filtroTxt + escopoTxt;

      if (verListToShow.length === 0) {
        verList.innerHTML = '<div class="text-xs text-slate-500 italic p-4 text-center">Nenhum vereador eleito obteve votos registrados nesta unidade.</div>';
        return;
      }

      const maxVotesVer = verListToShow[0] ? verListToShow[0][2] : 1;

      verListToShow.slice(0, 50).forEach((cand, idx) => {
        const [num, nome, votos] = cand;
        const isEleito = eleitosSet.includes(num);
        const cor = getCandidateColor(num);
        const relativePct = ((votos / (maxVotesVer || 1)) * 100).toFixed(1);

        const el = document.createElement('div');
        el.className = "flex items-center justify-between p-2 rounded-lg bg-black/25 hover:bg-black/50 border border-white/[0.04] transition group relative overflow-hidden";
        el.innerHTML = `
          <div class="flex items-center gap-2.5 truncate z-10">
            <span class="font-mono text-[10px] text-slate-500 w-4 text-right shrink-0">${idx + 1}</span>
            <span class="px-1.5 py-0.5 rounded text-[10px] font-mono font-bold shrink-0" style="color: ${cor}; background: ${cor}20; border: 1px solid ${cor}40">${num}</span>
            <div class="truncate">
              <div class="font-medium text-white text-xs truncate group-hover:text-emerald-300 transition" title="${nome}">${nome}</div>
              ${isEleito 
                ? '<span class="inline-flex items-center gap-1 text-[9px] font-mono text-emerald-400 font-bold"><span class="w-1.5 h-1.5 rounded-full bg-emerald-400"></span> ELEITO VEREADOR</span>' 
                : '<span class="text-[9px] font-mono text-slate-500">NÃO ELEITO</span>'}
            </div>
          </div>
          <div class="text-right shrink-0 font-mono z-10">
            <span class="font-extrabold text-xs ${isEleito ? 'text-emerald-300' : 'text-slate-200'}">${votos.toLocaleString('pt-BR')}</span>
            <span class="text-[9px] text-slate-500 ml-0.5">votos</span>
          </div>
          <div class="absolute bottom-0 left-0 right-0 h-[2px] bg-white/[0.03]">
            <div class="h-full rounded-full transition-all duration-300 ${isEleito ? 'bg-emerald-400/40' : 'bg-sky-400/30'}" style="width: ${relativePct}%"></div>
          </div>
        `;
        verList.appendChild(el);
      });
    }

    function renderBoletim2026() {
      let p2Data = [], p1Data = [], govData = [], deData = [], dfData = [], senData = [];

      if (selectedColegio) {
        p2Data = (selectedColegio.v26 && selectedColegio.v26.p2) ? selectedColegio.v26.p2 : [];
        p1Data = (selectedColegio.v26 && selectedColegio.v26.p1) ? selectedColegio.v26.p1 : [];
        govData = (selectedColegio.v26 && selectedColegio.v26.gov) ? selectedColegio.v26.gov : [];
        deData = (selectedColegio.v26 && selectedColegio.v26.de) ? selectedColegio.v26.de : [];
        dfData = (selectedColegio.v26 && selectedColegio.v26.df) ? selectedColegio.v26.df : [];
        senData = (selectedColegio.v26 && selectedColegio.v26.sen) ? selectedColegio.v26.sen : [];
      } else if (selectedTerritorio) {
        p2Data = (selectedTerritorio.v26 && selectedTerritorio.v26.p2) ? selectedTerritorio.v26.p2 : [];
        p1Data = (selectedTerritorio.v26 && selectedTerritorio.v26.p1) ? selectedTerritorio.v26.p1 : [];
        govData = (selectedTerritorio.v26 && selectedTerritorio.v26.gov) ? selectedTerritorio.v26.gov : [];
        deData = (selectedTerritorio.v26 && selectedTerritorio.v26.de) ? selectedTerritorio.v26.de : [];
        dfData = (selectedTerritorio.v26 && selectedTerritorio.v26.df) ? selectedTerritorio.v26.df : [];
        senData = (selectedTerritorio.v26 && selectedTerritorio.v26.sen) ? selectedTerritorio.v26.sen : [];
      } else {
        p2Data = (DATA.geral_2026 && DATA.geral_2026.p2) ? DATA.geral_2026.p2 : [];
        p1Data = (DATA.geral_2026 && DATA.geral_2026.p1) ? DATA.geral_2026.p1 : [];
        govData = (DATA.geral_2026 && DATA.geral_2026.gov) ? DATA.geral_2026.gov : [];
        deData = (DATA.geral_2026 && DATA.geral_2026.de) ? DATA.geral_2026.de : [];
        dfData = (DATA.geral_2026 && DATA.geral_2026.df) ? DATA.geral_2026.df : [];
        senData = (DATA.geral_2026 && DATA.geral_2026.sen) ? DATA.geral_2026.sen : [];
      }

      // PRESIDENTE 2º TURNO (Lula 13 vs Bolsonaro 22)
      const presContainer = document.getElementById('pres-top2-cards');
      if (presContainer) {
        presContainer.innerHTML = '';
        const totalPres2 = p2Data.reduce((acc, cur) => acc + cur[2], 0) || 1;
        p2Data.slice(0, 2).forEach(cand => {
          const [num, nome, votos] = cand;
          const pct = ((votos / totalPres2) * 100).toFixed(1);
          const cor = getCandidateColor(num);

          const card = document.createElement('div');
          card.className = "p-3 rounded-xl border border-white/[0.08] bg-slate-900/60 backdrop-blur flex flex-col justify-between";
          card.innerHTML = `
            <div>
              <div class="flex items-center justify-between mb-1.5">
                <span class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold" style="color: ${cor}; background: ${cor}20; border: 1px solid ${cor}40">Nº ${num}</span>
                <span class="text-xs font-mono font-bold text-white">${pct}%</span>
              </div>
              <div class="font-display font-bold text-white text-xs truncate" title="${nome}">${nome}</div>
            </div>
            <div class="mt-2.5 pt-1.5 border-t border-white/[0.06]">
              <div class="flex justify-between text-xs font-mono">
                <span class="text-[10px] text-slate-400">Votos</span>
                <span class="font-bold" style="color: ${cor}">${votos.toLocaleString('pt-BR')}</span>
              </div>
            </div>
          `;
          presContainer.appendChild(card);
        });
      }

      // PRESIDENTE 1º TURNO LIST
      const presT1List = document.getElementById('pres-t1-list');
      if (presT1List) {
        presT1List.innerHTML = '';
        if (p1Data.length > 0) {
          const t1Header = document.createElement('div');
          t1Header.className = "text-[10px] text-slate-400 font-mono mt-1 pt-1 border-t border-white/[0.04] flex items-center justify-between";
          t1Header.innerHTML = '<span>1º Turno (Destaques):</span>';
          presT1List.appendChild(t1Header);

          p1Data.slice(0, 4).forEach(cand => {
            const [num, nome, votos] = cand;
            const el = document.createElement('div');
            el.className = "flex items-center justify-between bg-black/30 p-1.5 rounded-lg border border-white/[0.04]";
            el.innerHTML = `
              <span class="text-slate-300 text-[11px] truncate"><strong class="font-mono text-slate-400">${num}</strong> &bull; ${nome.split('–')[0].trim()}</span>
              <span class="font-mono font-bold text-white ml-2 text-xs">${votos.toLocaleString('pt-BR')}</span>
            `;
            presT1List.appendChild(el);
          });
        }
      }

      // GOVERNADOR
      const govContainer = document.getElementById('gov-top2-cards');
      if (govContainer) {
        govContainer.innerHTML = '';
        const totalGov = govData.reduce((acc, cur) => acc + cur[2], 0) || 1;
        govData.slice(0, 2).forEach(cand => {
          const [num, nome, votos] = cand;
          const pct = ((votos / totalGov) * 100).toFixed(1);
          const cor = getCandidateColor(num);

          const card = document.createElement('div');
          card.className = "p-3 rounded-xl border border-white/[0.08] bg-slate-900/60 backdrop-blur flex flex-col justify-between";
          card.innerHTML = `
            <div>
              <div class="flex items-center justify-between mb-1.5">
                <span class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold" style="color: ${cor}; background: ${cor}20; border: 1px solid ${cor}40">Nº ${num}</span>
                <span class="text-xs font-mono font-bold text-white">${pct}%</span>
              </div>
              <div class="font-display font-bold text-white text-xs truncate" title="${nome}">${nome}</div>
            </div>
            <div class="mt-2.5 pt-1.5 border-t border-white/[0.06]">
              <div class="flex justify-between text-xs font-mono">
                <span class="text-[10px] text-slate-400">Votos</span>
                <span class="font-bold" style="color: ${cor}">${votos.toLocaleString('pt-BR')}</span>
              </div>
            </div>
          `;
          govContainer.appendChild(card);
        });
      }

      // DEPUTADOS ESTADUAIS
      const deList = document.getElementById('de-list');
      if (deList) {
        deList.innerHTML = '';
        const eleitosDeSet = DATA.eleitos_de || [];
        let listToShow = deData;
        if (filtroEleitosDe === 'eleitos') {
          listToShow = deData.filter(c => eleitosDeSet.includes(c[0]));
        }

        const badgeTotalDe = document.getElementById('badge-de-total');
        if (badgeTotalDe) badgeTotalDe.textContent = listToShow.length + " deputados na região";

        listToShow.slice(0, 30).forEach((cand, idx) => {
          const [num, nome, votos] = cand;
          const isEleito = eleitosDeSet.includes(num);
          const cor = getCandidateColor(num);

          const el = document.createElement('div');
          el.className = "flex items-center justify-between p-2 rounded-lg bg-black/25 hover:bg-black/50 border border-white/[0.04]";
          el.innerHTML = `
            <div class="flex items-center gap-2 truncate">
              <span class="font-mono text-[10px] text-slate-500 w-4 text-right shrink-0">${idx + 1}</span>
              <span class="px-1.5 py-0.5 rounded text-[10px] font-mono font-bold shrink-0" style="color: ${cor}; background: ${cor}20; border: 1px solid ${cor}40">${num}</span>
              <div class="truncate">
                <div class="font-medium text-white text-xs truncate" title="${nome}">${nome}</div>
                ${isEleito ? '<span class="text-[9px] font-mono text-emerald-400 font-bold">ELEITO ALECE</span>' : ''}
              </div>
            </div>
            <div class="text-right shrink-0 font-mono">
              <span class="font-bold text-xs text-white">${votos.toLocaleString('pt-BR')}</span>
            </div>
          `;
          deList.appendChild(el);
        });
      }

      // DEPUTADO FEDERAL & SENADOR
      const dfSummary = document.getElementById('df-summary');
      if (dfSummary) {
        dfSummary.innerHTML = '';
        const topDf = dfData[0];
        const topSen = senData[0];

        if (topDf) {
          dfSummary.innerHTML += `
            <div class="bg-black/30 p-2.5 rounded-lg border border-white/[0.06] flex items-center justify-between">
              <div>
                <span class="text-[10px] font-mono text-slate-400 block uppercase">Mais Votado Dep. Federal</span>
                <span class="font-bold text-white text-xs">${topDf[1]}</span>
              </div>
              <span class="font-mono font-bold text-sky-400 text-xs">${topDf[2].toLocaleString('pt-BR')} votos</span>
            </div>
          `;
        }
        if (topSen) {
          dfSummary.innerHTML += `
            <div class="bg-black/30 p-2.5 rounded-lg border border-white/[0.06] flex items-center justify-between">
              <div>
                <span class="text-[10px] font-mono text-slate-400 block uppercase">Mais Votado Senador</span>
                <span class="font-bold text-white text-xs">${topSen[1]}</span>
              </div>
              <span class="font-mono font-bold text-purple-400 text-xs">${topSen[2].toLocaleString('pt-BR')} votos</span>
            </div>
          `;
        }
      }
    }

    // GRID DOS BAIRROS
    function renderGrid34Bairros(filtro = '') {
      const container = document.getElementById('grid-34-bairros');
      if (!container) return;
      container.innerHTML = '';

      let lista = DATA.ranking_bairros || [];
      if (filtro) {
        const termo = filtro.toUpperCase();
        lista = lista.filter(b => b.nome.toUpperCase().includes(termo) || (b.macrosetor || '').toUpperCase().includes(termo));
      }

      lista.forEach((b, idx) => {
        const card = document.createElement('div');
        card.className = "glass-card p-4 flex flex-col justify-between border border-white/[0.08] hover:border-emerald-400/40 transition group cursor-pointer card-light-bar";
        card.onclick = () => focarBairroNoMapa(b.nome);

        const winPrefNome = b.win_pref_nome ? b.win_pref_nome.split('(')[0].split('–')[0].trim() : 'Sem votos';
        const winPresNome = b.win_pres_nome ? b.win_pres_nome.split('(')[0].split('–')[0].trim() : 'Sem votos';
        const topVerNome = b.top_ver_nome ? b.top_ver_nome.split('(')[0].split('–')[0].trim() : 'Sem votos';

        card.innerHTML = `
          <div>
            <div class="flex items-center justify-between mb-2">
              <span class="px-2 py-0.5 rounded-full text-[9px] font-mono font-bold bg-white/[0.04] text-slate-300 border border-white/[0.08] uppercase">
                ${(b.macrosetor || 'Geral').trim()}
              </span>
              <span class="font-mono text-[10px] text-slate-400 font-bold">${b.qtd_colegios} colégio(s) &bull; ${b.secoes} seções</span>
            </div>

            <div class="flex items-baseline justify-between gap-2">
              <h4 class="font-display font-extrabold text-white text-base tracking-tight group-hover:text-emerald-300 transition">
                ${b.nome}
              </h4>
              <span class="font-mono font-bold text-emerald-400 text-sm shrink-0">
                ${(b.eleitores || 0).toLocaleString('pt-BR')} <span class="text-[10px] font-normal text-slate-400">aptos</span>
              </span>
            </div>

            <!-- Dados Eleitorais do Bairro -->
            <div class="mt-3 pt-2.5 border-t border-white/[0.06] space-y-1.5 text-[11px]">
              <div class="flex items-center justify-between">
                <span class="text-slate-400">Prefeito (2024):</span>
                <span class="font-mono font-semibold text-sky-300">
                  ${winPrefNome} &bull; ${b.win_pref_pct || 0}%
                </span>
              </div>
              <div class="flex items-center justify-between">
                <span class="text-slate-400">Presidente (2026):</span>
                <span class="font-mono font-semibold ${b.win_pres_num === 13 ? 'text-rose-400' : 'text-emerald-400'}">
                  ${winPresNome} &bull; ${b.win_pres_pct || 0}%
                </span>
              </div>
              <div class="flex items-center justify-between truncate pt-0.5">
                <span class="text-slate-400 shrink-0">Top Vereador:</span>
                <span class="font-mono font-semibold text-purple-300 truncate ml-1 text-right" title="${b.top_ver_nome}">
                  ${topVerNome} (${b.top_ver_votos || 0}v)
                </span>
              </div>
            </div>
          </div>

          <div class="mt-3.5 pt-2 border-t border-white/[0.06] flex items-center justify-between text-xs">
            <span class="text-slate-500 font-mono text-[10px]">Posição #${idx + 1} em eleitores</span>
            <span class="text-emerald-400 font-semibold group-hover:underline flex items-center gap-1">
              <span>Focar no mapa</span> &rarr;
            </span>
          </div>
        `;
        container.appendChild(card);
      });
    }

    function filtrarGridBairros(val) {
      renderGrid34Bairros(val);
    }

    // SEÇÃO DUELO EXECUTIVO
    function renderDueloExecutivo() {
      const container = document.getElementById('duelo-cards-container');
      if (!container) return;
      container.innerHTML = '';

      // Card 1: Municipal 2024 (Prefeito)
      const prefList = (DATA.geral_2024 && DATA.geral_2024.pref) ? DATA.geral_2024.pref : [];
      const totalPref = prefList.reduce((acc, c) => acc + c[2], 0) || 1;

      const card2024 = document.createElement('div');
      card2024.className = "glass-card p-6 card-light-bar";
      
      let rows2024Html = '';
      prefList.slice(0, 3).forEach((cand, idx) => {
        const [num, nome, votos] = cand;
        const pct = ((votos / totalPref) * 100).toFixed(1);
        const cor = getCandidateColor(num);
        const isElected = idx === 0;

        rows2024Html += `
          <div>
            <div class="flex items-center justify-between mb-1.5">
              <div class="flex items-center gap-2">
                <span class="w-6 h-6 rounded-md font-mono font-bold text-xs flex items-center justify-center text-white" style="background: ${cor}">${num}</span>
                <span class="font-display font-bold text-white text-sm truncate max-w-[200px] sm:max-w-xs" title="${nome}">${nome}</span>
                ${isElected ? '<span class="px-1.5 py-0.5 rounded text-[9px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">ELEITO</span>' : ''}
              </div>
              <span class="font-mono font-extrabold text-sm" style="color: ${cor}">${votos.toLocaleString('pt-BR')} (${pct}%)</span>
            </div>
            <div class="w-full bg-white/[0.06] rounded-full h-2.5 overflow-hidden">
              <div class="h-full rounded-full" style="background: ${cor}; width: ${pct}%"></div>
            </div>
          </div>
        `;
      });

      let diffHtml24 = '';
      if (prefList.length >= 2) {
        const diff = prefList[0][2] - prefList[1][2];
        const diffPct = ((diff / totalPref) * 100).toFixed(1);
        const firstName = prefList[0][1].split('(')[0].split('–')[0].trim();
        diffHtml24 = `
          <div class="mt-5 pt-3 border-t border-white/[0.06] flex items-center justify-between text-xs text-slate-400">
            <span>Diferença pró-${firstName}:</span>
            <span class="font-mono font-bold text-emerald-400">+${diff.toLocaleString('pt-BR')} votos (+${diffPct}%)</span>
          </div>
        `;
      }

      card2024.innerHTML = `
        <div class="flex items-center justify-between mb-4">
          <span class="px-2.5 py-1 rounded-full bg-sky-500/15 text-sky-300 border border-sky-400/30 text-xs font-mono font-bold">
            MUNICIPAL 2024 &bull; PREFEITURA
          </span>
          <span class="text-xs font-mono text-slate-400">${totalPref.toLocaleString('pt-BR')} votos válidos</span>
        </div>
        <div class="space-y-4">
          ${rows2024Html}
        </div>
        ${diffHtml24}
      `;

      // Card 2: Geral 2026 (Presidente da República - 2º Turno Oficial)
      const presList = (DATA.geral_2026 && DATA.geral_2026.p2) ? DATA.geral_2026.p2 : [];
      const totalPres = presList.reduce((acc, c) => acc + c[2], 0) || 1;

      const card2026 = document.createElement('div');
      card2026.className = "glass-card p-6 card-light-bar";

      let rows2026Html = '';
      presList.slice(0, 2).forEach((cand, idx) => {
        const [num, nome, votos] = cand;
        const pct = ((votos / totalPres) * 100).toFixed(1);
        const cor = getCandidateColor(num);
        const isWinner = idx === 0;

        rows2026Html += `
          <div>
            <div class="flex items-center justify-between mb-1.5">
              <div class="flex items-center gap-2">
                <span class="w-6 h-6 rounded-md font-mono font-bold text-xs flex items-center justify-center text-white" style="background: ${cor}">${num}</span>
                <span class="font-display font-bold text-white text-sm truncate max-w-[200px] sm:max-w-xs" title="${nome}">${nome}</span>
                ${isWinner ? '<span class="px-1.5 py-0.5 rounded text-[9px] font-bold bg-rose-500/20 text-rose-300 border border-rose-500/30">1º LUGAR</span>' : ''}
              </div>
              <span class="font-mono font-extrabold text-sm" style="color: ${cor}">${votos.toLocaleString('pt-BR')} (${pct}%)</span>
            </div>
            <div class="w-full bg-white/[0.06] rounded-full h-2.5 overflow-hidden">
              <div class="h-full rounded-full" style="background: ${cor}; width: ${pct}%"></div>
            </div>
          </div>
        `;
      });

      let diffHtml26 = '';
      if (presList.length >= 2) {
        const diff = presList[0][2] - presList[1][2];
        const diffPct = ((diff / totalPres) * 100).toFixed(1);
        const firstName = presList[0][1].split('(')[0].split('–')[0].trim();
        diffHtml26 = `
          <div class="mt-5 pt-3 border-t border-white/[0.06] flex items-center justify-between text-xs text-slate-400">
            <span>Vantagem pró-${firstName} na cidade:</span>
            <span class="font-mono font-bold text-rose-400">+${diff.toLocaleString('pt-BR')} votos (+${diffPct}%)</span>
          </div>
        `;
      }

      card2026.innerHTML = `
        <div class="flex items-center justify-between mb-4">
          <span class="px-2.5 py-1 rounded-full bg-rose-500/15 text-rose-300 border border-rose-400/30 text-xs font-mono font-bold">
            GERAL 2026 &bull; 2º TURNO PRESIDENCIAL
          </span>
          <span class="text-xs font-mono text-slate-400">${totalPres.toLocaleString('pt-BR')} votos válidos</span>
        </div>
        <div class="space-y-4">
          ${rows2026Html}
        </div>
        ${diffHtml26}
      `;

      container.appendChild(card2024);
      container.appendChild(card2026);
    }

    // SEÇÃO BANCADA ELEITA
    function updateBancadaHeader() {
      const eyebrow = document.getElementById('bancada-eyebrow');
      const counterBadge = document.getElementById('bancada-counter-badge');
      const title = document.getElementById('bancada-title');
      const desc = document.getElementById('bancada-desc');

      if (currentAno === 2024) {
        const totalVagas = (DATA.eleitos_ver || []).length;
        if (eyebrow) eyebrow.textContent = `// CÂMARA MUNICIPAL DE ${DATA.nm_municipio.toUpperCase()}`;
        if (counterBadge) counterBadge.textContent = `${totalVagas} VAGAS`;
        if (title) title.textContent = `Os ${totalVagas} Vereadores Eleitos (Mandato 2025–2028)`;
        if (desc) desc.textContent = `Lista oficial dos parlamentares municipais eleitos para a Câmara de ${DATA.nm_municipio} com a votação consolidada no município.`;
      } else {
        if (eyebrow) eyebrow.textContent = `// BANCADA PARLAMENTAR DE ${DATA.nm_municipio.toUpperCase()} (2026)`;
        if (bancadaCargo2026 === 'de') {
          if (counterBadge) counterBadge.textContent = "46 VAGAS ALECE";
          if (title) title.textContent = `Deputados Estaduais Mais Votados em ${DATA.nm_municipio}`;
          if (desc) desc.textContent = `Votação apurada no município para Deputado Estadual (ALECE), com destaque para eleitos.`;
        } else if (bancadaCargo2026 === 'df') {
          if (counterBadge) counterBadge.textContent = "22 VAGAS CÂMARA";
          if (title) title.textContent = `Deputados Federais Mais Votados em ${DATA.nm_municipio}`;
          if (desc) desc.textContent = `Votação apurada no município para a Câmara dos Deputados.`;
        } else {
          if (counterBadge) counterBadge.textContent = "SENADO FEDERAL";
          if (title) title.textContent = `Senadores Mais Votados em ${DATA.nm_municipio}`;
          if (desc) desc.textContent = `Votação consolidada para o Senado Federal no município.`;
        }
      }
    }

    function renderBancadaToolbar() {
      const toolbar = document.getElementById('bancada-toolbar');
      if (!toolbar) return;
      toolbar.innerHTML = '';

      if (currentAno === 2026) {
        const segGroup = document.createElement('div');
        segGroup.className = "flex items-center gap-1 bg-black/40 p-1 rounded-xl border border-white/[0.08]";

        const cargos = [
          { id: 'de', label: 'Dep. Estadual' },
          { id: 'df', label: 'Dep. Federal' },
          { id: 'sen', label: 'Senador' }
        ];

        cargos.forEach(c => {
          const btn = document.createElement('button');
          btn.className = bancadaCargo2026 === c.id
            ? "px-3 py-1 rounded-lg text-xs font-bold bg-white text-slate-950 transition"
            : "px-3 py-1 rounded-lg text-xs font-medium text-slate-300 hover:text-white transition";
          btn.textContent = c.label;
          btn.onclick = () => {
            bancadaCargo2026 = c.id;
            renderBancadaEleita();
          };
          segGroup.appendChild(btn);
        });
        toolbar.appendChild(segGroup);
      }

      // Toggle Apenas Eleitos
      const btnToggle = document.createElement('button');
      btnToggle.className = bancadaApenasEleitos
        ? "px-3 py-1.5 rounded-xl text-xs font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-400/40 transition flex items-center gap-1.5"
        : "px-3 py-1.5 rounded-xl text-xs font-medium bg-white/[0.04] text-slate-400 hover:text-white border border-white/[0.08] transition flex items-center gap-1.5";
      btnToggle.innerHTML = bancadaApenasEleitos
        ? '<span>🛡️</span> Exibindo: Apenas Eleitos'
        : '<span>👥</span> Exibindo: Todos os Votados';
      btnToggle.onclick = () => {
        bancadaApenasEleitos = !bancadaApenasEleitos;
        renderBancadaEleita();
      };
      toolbar.appendChild(btnToggle);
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
        const raw = (DATA.geral_2024 && DATA.geral_2024.ver) ? DATA.geral_2024.ver : [];
        list = bancadaApenasEleitos
          ? raw.filter(c => electedSet.includes(c[0]))
          : raw.slice(0, 45);
        cargoTag = 'Vereador';
      } else {
        if (bancadaCargo2026 === 'de') {
          electedSet = DATA.eleitos_de || [];
          const raw = (DATA.geral_2026 && DATA.geral_2026.de) ? DATA.geral_2026.de : [];
          list = bancadaApenasEleitos
            ? raw.filter(c => electedSet.includes(c[0]))
            : raw.slice(0, 46);
          cargoTag = 'Dep. Estadual (ALECE)';
        } else if (bancadaCargo2026 === 'df') {
          electedSet = DATA.eleitos_df || [];
          const raw = (DATA.geral_2026 && DATA.geral_2026.df) ? DATA.geral_2026.df : [];
          list = bancadaApenasEleitos
            ? raw.filter(c => electedSet.includes(c[0]))
            : raw.slice(0, 30);
          cargoTag = 'Dep. Federal';
        } else {
          electedSet = DATA.eleitos_sen || [131];
          const raw = (DATA.geral_2026 && DATA.geral_2026.sen) ? DATA.geral_2026.sen : [];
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

    // SEÇÃO DOS MACROSETORES
    function renderMacrosetoresCards() {
      const container = document.getElementById('grid-macrosetores-cards');
      if (!container) return;
      container.innerHTML = '';

      const setores = (DATA.territorios_setores && DATA.territorios_setores.features) ? DATA.territorios_setores.features : [];
      setores.forEach(feat => {
        const p = feat.properties;
        const card = document.createElement('div');
        card.className = "glass-card p-4 flex flex-col justify-between card-light-bar border border-white/[0.08] hover:border-sky-400/40 transition group cursor-pointer";
        card.onclick = () => focarSetorNoMapa(p.nome);
        card.innerHTML = `
          <div>
            <div class="flex items-center justify-between mb-2">
              <span class="w-3 h-3 rounded-full" style="background: ${p.cor}; box-shadow: 0 0 10px ${p.cor}"></span>
              <span class="font-mono text-[10px] font-bold text-slate-400 uppercase">${p.qtd_colegios} colégios</span>
            </div>
            <h4 class="font-display font-bold text-white text-sm tracking-tight group-hover:text-sky-300 transition">${p.nome}</h4>
            <p class="text-[11px] text-slate-400 mt-1 line-clamp-2">${p.bairros && p.bairros.length ? p.bairros.slice(0, 4).join(', ') + '...' : 'Zona distrital e rural'}</p>
          </div>
          <div class="mt-4 pt-2 border-t border-white/[0.06] flex items-center justify-between">
            <span class="font-mono text-xs font-extrabold text-sky-400">${(p.eleitores || 0).toLocaleString('pt-BR')} aptos</span>
            <span class="text-[10px] text-sky-400 group-hover:underline font-semibold">&rarr; Focar</span>
          </div>
        `;
        container.appendChild(card);
      });
    }

    // DROPDOWN AUTOCOMPLETE DOS 184 MUNICÍPIOS
    function showCityDropdown() {
      const menu = document.getElementById('city-dropdown-menu');
      if (menu) {
        menu.classList.remove('hidden');
        filterCityDropdown(document.getElementById('city-search-input').value);
      }
    }

    function hideCityDropdown() {
      const menu = document.getElementById('city-dropdown-menu');
      if (menu) menu.classList.add('hidden');
    }

    function clearCitySearch() {
      const input = document.getElementById('city-search-input');
      if (input) {
        input.value = '';
        input.focus();
        filterCityDropdown('');
      }
      document.getElementById('btn-clear-search').classList.add('hidden');
    }

    function filterCityDropdown(query = '') {
      const menu = document.getElementById('city-dropdown-menu');
      const btnClear = document.getElementById('btn-clear-search');
      if (!menu) return;

      if (query) btnClear.classList.remove('hidden');
      else btnClear.classList.add('hidden');

      const term = query.toUpperCase().trim();
      let filtered = CITIES_LIST;
      if (term) {
        filtered = CITIES_LIST.filter(c => c.nome.toUpperCase().includes(term));
      }

      if (filtered.length === 0) {
        menu.innerHTML = '<div class="p-3 text-xs text-slate-400 text-center">Nenhum município encontrado.</div>';
        return;
      }

      menu.innerHTML = '';
      filtered.slice(0, 30).forEach(c => {
        const isCurrent = String(c.cd) === String(DATA.cd_municipio);
        const item = document.createElement('div');
        item.className = `p-2.5 rounded-lg flex items-center justify-between cursor-pointer transition ${isCurrent ? 'bg-sky-500/20 text-sky-300 font-bold' : 'hover:bg-white/[0.08] text-slate-200'}`;
        item.onclick = () => switchCity(c.cd);
        item.innerHTML = `
          <div class="flex items-center gap-2">
            <span class="text-xs">📍</span>
            <span class="text-xs">${c.nome}</span>
            ${isCurrent ? '<span class="text-[9px] px-1.5 py-0.2 rounded bg-sky-500/30 text-sky-300 border border-sky-400/30">ATIVO</span>' : ''}
          </div>
          <div class="text-right text-[10px] font-mono text-slate-400">
            <span>${c.eleitores.toLocaleString('pt-BR')} aptos</span> &bull; <span>${c.secoes} sec</span>
          </div>
        `;
        menu.appendChild(item);
      });
    }

    // Fechar dropdown ao clicar fora
    document.addEventListener('click', (e) => {
      const menu = document.getElementById('city-dropdown-menu');
      const input = document.getElementById('city-search-input');
      if (menu && !menu.contains(e.target) && e.target !== input) {
        hideCityDropdown();
      }
    });

    // INICIALIZAÇÃO NO CARREGAMENTO DA PÁGINA
    window.addEventListener('DOMContentLoaded', () => {
      // Checar se há hash na URL para abrir outra cidade direto (ex: /ce/#13897)
      const hash = window.location.hash.replace('#', '').trim();
      if (hash && hash !== String(DATA.cd_municipio)) {
        switchCity(hash);
      }

      initMap();
    });
  </script>
</body>
</html>
"""

def main():
    print("[*] Lendo dados base (Juazeiro do Norte, Cidades Index, Leaflet)...")
    with open(JUAZEIRO_RICH_PATH, 'r', encoding='utf-8') as f:
        juazeiro_data = json.load(f)
    
    with open(CITIES_INDEX_PATH, 'r', encoding='utf-8') as f:
        cities_index = json.load(f)

    with open(LEAFLET_CSS_PATH, 'r', encoding='utf-8') as f:
        leaflet_css = f.read()

    with open(LEAFLET_JS_PATH, 'r', encoding='utf-8') as f:
        leaflet_js = f.read()

    data_json_str = json.dumps(juazeiro_data, ensure_ascii=False)
    cities_json_str = json.dumps(cities_index, ensure_ascii=False)

    print(f"[OK] Juazeiro do Norte carregado ({len(juazeiro_data['colegios'])} colégios, {len(juazeiro_data['ranking_bairros'])} bairros).")
    print(f"[OK] Cidades indexadas: {len(cities_index)} municípios.")

    template = get_template()
    html_content = (template
                    .replace("__DATA_JSON__", data_json_str)
                    .replace("__CITIES_JSON__", cities_json_str)
                    .replace("__LEAFLET_CSS__", leaflet_css)
                    .replace("__LEAFLET_JS__", leaflet_js)
                    .replace("__CARTO_KEY__", CARTO_API_KEY))

    with open(OUTPUT_HTML, 'w', encoding='utf-8') as f:
        f.write(html_content)

    size_kb = os.path.getsize(OUTPUT_HTML) / 1024
    print(f"[OK] Portal Universal Scrolltide gerado com sucesso em '{OUTPUT_HTML}' ({size_kb:.1f} KB)!")

if __name__ == "__main__":
    main()
