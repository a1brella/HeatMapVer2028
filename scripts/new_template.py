# -*- coding: utf-8 -*-
"""
Design Cinematic e Executivo inspirado no Scrolltide (templates Synapse, Valmora, Selene, Helix):
- Hero Section editorial com tipografia de alto impacto (Space Grotesk + Plus Jakarta Sans + JetBrains Mono)
- 4 Cards HUD de Telemetria com ambient glow e dados consolidados
- Centro de Comando Geoespacial (Mapa Tático com docks flutuantes integrados)
- Nova Camada Territorial: 34 Bairros Oficiais de Juazeiro do Norte com polígonos contíguos
- Seção Completa: Ranking & Inteligência Eleitoral dos 34 Bairros de Juazeiro do Norte
- Seção de Duelo Executivo (Glêdson vs Fernando Santana / Lula vs Bolsonaro)
- Seção da Bancada Eleita (Os 21 Vereadores de Juazeiro & Deputados ALECE)
- Seção dos 5 Macrosetores Territoriais com botões interativos 'Focar no Mapa'
"""

def get_html_template():
    return """<!DOCTYPE html>
<html lang="pt-BR" class="dark scroll-smooth">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Juazeiro do Norte &bull; Inteligência Eleitoral 2028</title>
  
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
      height: 1.5px;
      background: linear-gradient(90deg, transparent, rgba(56, 189, 248, 0.8), rgba(168, 85, 247, 0.8), transparent);
    }

    #map {
      height: 680px;
      min-height: 560px;
      width: 100%;
      border-radius: 1rem;
      z-index: 10;
    }

    /* Custom Scrollbar */
    .custom-scrollbar::-webkit-scrollbar {
      width: 5px;
      height: 5px;
    }
    .custom-scrollbar::-webkit-scrollbar-track {
      background: rgba(10, 14, 22, 0.3);
    }
    .custom-scrollbar::-webkit-scrollbar-thumb {
      background: rgba(255, 255, 255, 0.15);
      border-radius: 9999px;
    }
    .custom-scrollbar::-webkit-scrollbar-thumb:hover {
      background: rgba(255, 255, 255, 0.30);
    }

    /* Leaflet Popups & Tooltips */
    .leaflet-popup-content-wrapper {
      background: rgba(8, 12, 22, 0.96) !important;
      color: #f1f5f9 !important;
      border: 1px solid rgba(255, 255, 255, 0.16) !important;
      border-radius: 1.25rem !important;
      box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.9) !important;
      backdrop-filter: blur(20px) !important;
    }
    .leaflet-popup-tip {
      background: rgba(8, 12, 22, 0.96) !important;
    }
    .leaflet-container {
      background: #04060a !important;
    }
    .leaflet-control-layers {
      background: rgba(8, 12, 22, 0.92) !important;
      color: #f8fafc !important;
      border: 1px solid rgba(255, 255, 255, 0.14) !important;
      border-radius: 0.875rem !important;
      font-size: 11px !important;
      backdrop-filter: blur(16px) !important;
    }
    .custom-tooltip {
      background: rgba(8, 11, 20, 0.95) !important;
      border: 1px solid rgba(255, 255, 255, 0.16) !important;
      border-radius: 12px !important;
      box-shadow: 0 16px 36px rgba(0, 0, 0, 0.85), inset 0 1px 0 rgba(255,255,255,0.14) !important;
      backdrop-filter: blur(20px) !important;
      color: #f8fafc !important;
      padding: 10px 14px !important;
    }

    /* Bolinhas de Candidato (Radar Beacon com Aura Glow) */
    .cand-badge {
      display: flex;
      align-items: center;
      justify-content: center;
      font-family: 'JetBrains Mono', monospace;
      font-weight: 800;
      color: #ffffff;
      border: 1.5px solid rgba(255, 255, 255, 0.92);
      box-shadow: 0 6px 18px rgba(0,0,0,0.7), inset 0 1px 1px rgba(255,255,255,0.5);
      cursor: pointer;
      transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1);
      user-select: none;
    }
    .cand-badge:hover {
      transform: scale(1.24);
      z-index: 1000 !important;
      box-shadow: 0 0 28px rgba(255, 255, 255, 0.95), 0 0 14px currentColor;
    }
    .cand-badge.selected {
      transform: scale(1.36);
      border: 2.5px solid #38bdf8 !important;
      box-shadow: 0 0 35px #38bdf8, 0 0 15px #ffffff !important;
      z-index: 1001 !important;
    }

    /* Tags das Macrozonas e Bairros */
    .regiao-label-tag {
      background: rgba(8, 11, 20, 0.92);
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
      border: 1px solid rgba(255, 255, 255, 0.20);
      border-radius: 9999px;
      padding: 4px 12px;
      font-family: 'Space Grotesk', sans-serif;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.04em;
      text-transform: uppercase;
      box-shadow: 0 8px 20px rgba(0,0,0,0.75), inset 0 1px 0 rgba(255,255,255,0.18);
      white-space: nowrap;
      transition: all 0.2s;
    }
    .regiao-label-tag:hover {
      transform: scale(1.08);
      border-color: rgba(255, 255, 255, 0.5);
      box-shadow: 0 0 20px rgba(255,255,255,0.5);
    }
    .regiao-label-tag.selected {
      border: 2px solid #ffffff !important;
      box-shadow: 0 0 24px rgba(255,255,255,0.85) !important;
      background: rgba(12, 16, 28, 0.98) !important;
    }
  </style>
</head>
<body class="antialiased flex flex-col min-h-screen">

  <!-- ============================================================ -->
  <!-- 1. FLOATING ISLAND NAVBAR (Scrolltide Dock)                  -->
  <!-- ============================================================ -->
  <header class="sticky top-3 z-50 px-4 sm:px-6">
    <div class="max-w-7xl mx-auto glass-dock rounded-2xl py-2.5 px-4 sm:px-6 flex flex-wrap items-center justify-between gap-4 card-light-bar">
      
      <!-- Brand & Status -->
      <div class="flex items-center gap-3">
        <a href="#hero" class="flex items-center gap-3 group">
          <div class="relative flex items-center justify-center w-10 h-10 rounded-xl bg-gradient-to-tr from-sky-500 via-indigo-600 to-purple-600 text-white font-display font-black text-sm shadow-[0_0_20px_rgba(56,189,248,0.4)] group-hover:scale-105 transition">
            JN
            <div class="absolute -bottom-0.5 -right-0.5 w-2.5 h-2.5 rounded-full bg-emerald-400 border-2 border-slate-950"></div>
          </div>
          <div>
            <div class="flex items-center gap-2">
              <span class="font-display font-extrabold text-sm sm:text-base tracking-tight text-white uppercase">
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

      <!-- Quick Section Anchor Links -->
      <nav class="hidden lg:flex items-center gap-1 text-xs font-semibold text-slate-300">
        <a href="#mapa" class="px-3 py-1.5 rounded-lg hover:text-white hover:bg-white/[0.04] transition">🗺️ Mapa Tático</a>
        <a href="#bairros" class="px-3 py-1.5 rounded-lg hover:text-white hover:bg-white/[0.04] transition">🏘️ 34 Bairros</a>
        <a href="#duelo" class="px-3 py-1.5 rounded-lg hover:text-white hover:bg-white/[0.04] transition">⚖️ Duelo Executivo</a>
        <a href="#eleitos" id="nav-eleitos-link" class="px-3 py-1.5 rounded-lg hover:text-white hover:bg-white/[0.04] transition">🏛️ Bancada Eleita</a>
        <a href="#macrosetores" class="px-3 py-1.5 rounded-lg hover:text-white hover:bg-white/[0.04] transition">📍 5 Macrosetores</a>
      </nav>

      <!-- SELETOR DE ANO (Hardware Segmented Switch) -->
      <div class="flex items-center gap-1 bg-black/50 p-1 rounded-xl border border-white/[0.08] backdrop-blur-md">
        <button id="btn-ano-2024" onclick="setAno(2024)" class="px-3.5 py-1.5 rounded-lg text-xs font-bold transition-all bg-gradient-to-r from-sky-500/25 to-indigo-500/25 text-white border border-sky-400/35 shadow-[0_0_15px_rgba(56,189,248,0.25)]">
          🏛️ 2024 &bull; Municipal
        </button>
        <button id="btn-ano-2026" onclick="setAno(2026)" class="px-3.5 py-1.5 rounded-lg text-xs font-medium transition-all text-slate-400 hover:text-white hover:bg-white/[0.04]">
          🇧🇷 2026 &bull; Geral
        </button>
      </div>

    </div>
  </header>

  <!-- ============================================================ -->
  <!-- 2. EDITORIAL HERO SECTION (Scrolltide Cinematic Headline)    -->
  <!-- ============================================================ -->
  <section id="hero" class="max-w-7xl mx-auto px-4 sm:px-6 pt-10 pb-6 w-full">
    
    <!-- Eyebrow Pill -->
    <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/[0.03] border border-white/[0.08] text-xs font-mono text-slate-300 mb-4 backdrop-blur">
      <span class="relative flex h-2 w-2">
        <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
        <span class="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
      </span>
      <span>BASE OFICIAL TRE-CE &bull; 674 SEÇÕES &bull; 109 COLÉGIOS &bull; 34 BAIRROS MAPEADOS</span>
    </div>

    <!-- Massive Cinematic Headline -->
    <div class="max-w-4xl">
      <h1 class="font-display font-extrabold text-3xl sm:text-5xl lg:text-6xl tracking-tight text-white leading-[1.08]">
        A Batalha dos Votos em <br>
        <span class="bg-gradient-to-r from-sky-400 via-indigo-300 to-purple-400 bg-clip-text text-transparent">
          Juazeiro do Norte.
        </span>
      </h1>
      <p class="mt-4 text-base sm:text-lg text-slate-400 font-light max-w-2xl leading-relaxed">
        Plataforma analítica geoespacial para planejamento de mandato e campanha eleitoral. Analise a votação por colégio eleitoral, pelos 34 bairros e pelas 5 macrozonas estratégicas.
      </p>
    </div>

    <!-- 4 HUD KPI Telemetry Cards -->
    <div class="grid grid-cols-2 md:grid-cols-4 gap-3.5 sm:gap-4 mt-8">
      
      <!-- KPI 1: Eleitores -->
      <div class="glass-card p-4 card-light-bar">
        <div class="flex items-center justify-between text-slate-400 text-xs font-display font-semibold uppercase tracking-wider mb-1">
          <span>Eleitorado Apto</span>
          <span class="text-sky-400 font-mono text-[10px]">+8,4%</span>
        </div>
        <div class="text-2xl sm:text-3xl font-mono font-extrabold text-white tracking-tight">196.199</div>
        <div class="text-[11px] text-slate-400 mt-1">3º maior colégio eleitoral do Ceará</div>
      </div>

      <!-- KPI 2: Bairros & Seções -->
      <div class="glass-card p-4 card-light-bar">
        <div class="flex items-center justify-between text-slate-400 text-xs font-display font-semibold uppercase tracking-wider mb-1">
          <span>Bairros & Seções</span>
          <span class="text-emerald-400 font-mono text-[10px]">34 Bairros</span>
        </div>
        <div class="text-2xl sm:text-3xl font-mono font-extrabold text-emerald-400 tracking-tight">674 <span class="text-sm font-normal text-slate-400">seções</span></div>
        <div class="text-[11px] text-slate-400 mt-1">109 locais de votação ativos</div>
      </div>

      <!-- KPI 3: Vencedor 2024 -->
      <div class="glass-card p-4 card-light-bar">
        <div class="flex items-center justify-between text-slate-400 text-xs font-display font-semibold uppercase tracking-wider mb-1">
          <span>Prefeito (2024)</span>
          <span class="text-sky-400 font-mono text-[10px]">53,2%</span>
        </div>
        <div class="text-xl sm:text-2xl font-mono font-extrabold text-sky-400 tracking-tight truncate">Glêdson Bezerra</div>
        <div class="text-[11px] text-slate-400 mt-1 font-mono">83.504 votos (vantagem de 11.458)</div>
      </div>

      <!-- KPI 4: Líder 2026 -->
      <div class="glass-card p-4 card-light-bar">
        <div class="flex items-center justify-between text-slate-400 text-xs font-display font-semibold uppercase tracking-wider mb-1">
          <span>Presidente (2026)</span>
          <span class="text-rose-400 font-mono text-[10px]">65,8%</span>
        </div>
        <div class="text-xl sm:text-2xl font-mono font-extrabold text-rose-400 tracking-tight truncate">Lula (PT)</div>
        <div class="text-[11px] text-slate-400 mt-1 font-mono">100.864 votos em Juazeiro</div>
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
      <div class="flex items-center gap-2.5 flex-wrap">
        <div class="flex items-center gap-1.5 text-[11px] font-display font-bold text-slate-400 uppercase tracking-wider">
          <svg class="w-3.5 h-3.5 text-sky-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 20l-5.447-2.724A2 2 0 013 15.382V6a2 2 0 011.553-1.954L9 2m0 18l6-3m-6 3V2m6 15l5.447 2.724A2 2 0 0022 17.724V8.4a2 2 0 00-1.553-1.954L15 4m0 13V4m0 0L9 2"/></svg>
          <span>Líder na Bolinha:</span>
        </div>

        <!-- Botões 2024 -->
        <div id="cargos-bar-2024" class="flex items-center gap-1 bg-black/40 p-0.5 rounded-xl border border-white/[0.08]">
          <button id="btn-cargo-pref" onclick="setCargoView('pref')" class="px-3 py-1 rounded-lg text-xs font-bold bg-sky-500/20 text-sky-300 border border-sky-400/40 transition shadow-[0_0_12px_rgba(56,189,248,0.25)]">
            Prefeito (20 vs 13)
          </button>
          <button id="btn-cargo-ver" onclick="setCargoView('ver')" class="px-3 py-1 rounded-lg text-xs font-medium text-slate-400 hover:text-white transition">
            Vereador Mais Votado
          </button>
        </div>

        <!-- Botões 2026 -->
        <div id="cargos-bar-2026" class="hidden flex items-center gap-1 bg-black/40 p-0.5 rounded-xl border border-white/[0.08]">
          <button id="btn-cargo-pres" onclick="setCargoView('pres')" class="px-3 py-1 rounded-lg text-xs font-bold bg-sky-500/20 text-sky-300 border border-sky-400/40 transition shadow-[0_0_12px_rgba(56,189,248,0.25)]">
            Presidente (13 vs 22)
          </button>
          <button id="btn-cargo-de" onclick="setCargoView('de')" class="px-3 py-1 rounded-lg text-xs font-medium text-slate-400 hover:text-white transition">
            Dep. Estadual
          </button>
          <button id="btn-cargo-gov" onclick="setCargoView('gov')" class="px-3 py-1 rounded-lg text-xs font-medium text-slate-400 hover:text-white transition">
            Governador
          </button>
          <button id="btn-cargo-df" onclick="setCargoView('df')" class="px-3 py-1 rounded-lg text-xs font-medium text-slate-400 hover:text-white transition">
            Dep. Federal
          </button>
        </div>
      </div>

      <!-- Command Palette Search (Escola ou Bairro) -->
      <div class="relative flex-1 max-w-sm">
        <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-500">
          <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/></svg>
        </div>
        <input id="input-colegio" type="text" placeholder="Localizar escola ou bairro (ex: Pirajá, Frei Damião)..." 
               oninput="onBuscaColegio(this.value)" 
               class="w-full bg-white/[0.03] border border-white/[0.08] hover:border-white/[0.16] focus:border-sky-400/50 rounded-xl pl-9 pr-3 py-1.5 text-xs text-white placeholder-slate-500 focus:outline-none transition shadow-inner">
      </div>

    </div>

    <!-- Grid do Mapa + Dossiê (7 colunas / 5 colunas) -->
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start">
      
      <!-- COLUNA ESQUERDA: MAPA TÁTICO -->
      <div class="lg:col-span-7 flex flex-col gap-3">
        <div class="glass-card p-4 flex flex-col card-light-bar shadow-2xl">
          
          <!-- Top bar dentro do mapa: Camadas com os 34 Bairros! -->
          <div class="flex flex-wrap items-center justify-between gap-2 mb-3">
            <div class="flex items-center gap-2">
              <span class="w-2.5 h-2.5 rounded-full bg-sky-400 animate-pulse"></span>
              <span class="font-display text-xs font-bold text-white uppercase tracking-wider">Território de Juazeiro do Norte</span>
            </div>

            <!-- Camadas Territoriais: 5 Macrosetores | 34 Bairros | Zonas TRE | Ocultar -->
            <div class="flex items-center gap-1.5">
              <span class="text-[11px] text-slate-400 font-medium hidden sm:inline">Camada:</span>
              <div class="flex items-center gap-1 bg-black/40 p-0.5 rounded-xl border border-white/[0.08] text-xs">
                <button id="btn-mode-setores" onclick="setTerritorioMode('setores')" class="px-2 py-1 rounded-lg text-xs font-bold bg-sky-500/20 text-sky-300 border border-sky-400/35 transition">
                  5 Macrosetores
                </button>
                <button id="btn-mode-bairros" onclick="setTerritorioMode('bairros')" class="px-2 py-1 rounded-lg text-xs font-medium text-slate-400 hover:text-white transition">
                  34 Bairros
                </button>
                <button id="btn-mode-zonas" onclick="setTerritorioMode('zonas')" class="px-2 py-1 rounded-lg text-xs font-medium text-slate-400 hover:text-white transition">
                  Zonas TRE
                </button>
                <button id="btn-mode-none" onclick="setTerritorioMode('none')" class="px-2 py-1 rounded-lg text-xs font-medium text-slate-400 hover:text-white transition">
                  Ocultar
                </button>
              </div>
              <button onclick="resetMapView()" class="px-2.5 py-1 bg-white/[0.04] hover:bg-white/[0.08] text-slate-300 rounded-lg border border-white/[0.08] transition text-xs font-medium">
                Centralizar
              </button>
            </div>
          </div>

          <!-- Container do Leaflet -->
          <div class="relative flex-1 rounded-xl overflow-hidden border border-white/[0.08] bg-black/70 shadow-inner">
            <div id="map"></div>

            <!-- Legenda Flutuante HUD -->
            <div class="absolute bottom-3 left-3 z-[400] glass-dock rounded-xl p-3 text-xs shadow-2xl flex flex-col gap-1.5 pointer-events-none max-w-xs border border-white/[0.14]">
              <div id="map-legend-title" class="font-display text-[10px] font-bold uppercase tracking-wider text-slate-400">5 Macrosetores Territoriais</div>
              <div id="map-legend-content"></div>
            </div>
          </div>

        </div>
      </div>

      <!-- COLUNA DIREITA: DOSSIÊ DE INTELIGÊNCIA EXECUTIVA -->
      <div class="lg:col-span-5 flex flex-col gap-4">
        
        <!-- CARD CABEÇALHO DO LOCAL / SETOR / BAIRRO -->
        <div id="colegio-header-card" class="glass-card p-5 card-light-bar">
          <div class="flex items-center justify-between mb-2">
            <div class="flex items-center gap-2">
              <span id="badge-tipo" class="px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold bg-sky-500/15 text-sky-300 border border-sky-400/30 uppercase tracking-wider">
                Visão Geral Consolidada
              </span>
              <span id="badge-zona" class="text-xs text-slate-400 font-medium">Juazeiro do Norte</span>
            </div>
            <button id="btn-voltar-cidade" onclick="desmarcarTudo()" class="hidden text-xs text-sky-400 hover:text-sky-300 underline font-semibold transition">
              &larr; Ver Toda a Cidade
            </button>
          </div>

          <h2 id="local-nome" class="font-display text-lg font-extrabold text-white tracking-tight leading-snug">
            Resultado Geral da Cidade (109 Colégios)
          </h2>
          <p id="local-bairro" class="text-xs text-slate-400 mt-1">Todos os 34 Bairros Mapeados</p>
          <p id="local-endereco" class="text-[11px] text-slate-500 mt-0.5">Toque em qualquer bairro ou setor no mapa para ver seu apanhado geral ou em uma escola para abrir seu boletim</p>

          <!-- Métricas Rápidas do Local -->
          <div class="grid grid-cols-2 gap-3 mt-4 pt-3 border-t border-white/[0.06]">
            <div class="bg-black/35 p-2.5 rounded-xl border border-white/[0.06]">
              <div class="text-[10px] text-slate-400 uppercase font-display font-semibold tracking-wider">Eleitores Aptos</div>
              <div id="local-eleitores" class="text-base font-mono font-extrabold text-sky-400 mt-0.5">196.199</div>
            </div>
            <div class="bg-black/35 p-2.5 rounded-xl border border-white/[0.06]">
              <div class="text-[10px] text-slate-400 uppercase font-display font-semibold tracking-wider">Capacidade</div>
              <div id="local-secoes" class="text-base font-mono font-extrabold text-purple-400 mt-0.5">674 seções</div>
            </div>
          </div>
        </div>

        <!-- SEÇÃO 2024: PREFEITO & VEREADOR -->
        <div id="container-ano-2024" class="flex flex-col gap-4 flex-1">
          
          <!-- CARD PREFEITO 2024 -->
          <div class="glass-card p-4">
            <div class="flex items-center justify-between mb-3 border-b border-white/[0.06] pb-2">
              <div class="flex items-center gap-2">
                <span class="w-2 h-2 rounded-full bg-sky-400"></span>
                <h3 class="font-display font-bold text-sm text-white">Prefeito (Resultado 2024)</h3>
              </div>
              <span id="badge-turno-pref" class="text-[10px] font-mono text-slate-400 uppercase font-bold">1º Turno Oficial</span>
            </div>

            <!-- Disputa Direta Glêdson (20) vs Fernando Santana (13) -->
            <div class="grid grid-cols-2 gap-3 mb-3" id="pref-top2-cards"></div>

            <!-- Outros Candidatos a Prefeito -->
            <div id="pref-outros-list" class="space-y-1 text-xs"></div>
          </div>

          <!-- CARD VEREADOR 2024 -->
          <div class="glass-card p-4 flex-1 flex flex-col">
            <div class="flex flex-wrap items-center justify-between gap-2 mb-3 border-b border-white/[0.06] pb-2">
              <div class="flex items-center gap-2">
                <span class="w-2 h-2 rounded-full bg-purple-400"></span>
                <h3 class="font-display font-bold text-sm text-white">Vereador &bull; Votação Nominal</h3>
              </div>

              <!-- Seletor: Todos vs Apenas Eleitos -->
              <div class="flex items-center gap-1.5">
                <span id="badge-ver-total" class="text-[10px] font-mono text-purple-300 font-bold bg-purple-500/20 px-2 py-0.5 rounded-full border border-purple-500/30">
                  Top Candidatos
                </span>
                <div class="flex items-center bg-black/40 p-0.5 rounded-lg border border-white/[0.08]">
                  <button id="btn-filter-ver-todos" onclick="setFiltroEleitos('ver', 'todos')" class="px-2.5 py-0.5 rounded font-bold bg-purple-600/30 text-purple-200 border border-purple-500/40 transition text-[10px]">
                    Todos
                  </button>
                  <button id="btn-filter-ver-eleitos" onclick="setFiltroEleitos('ver', 'eleitos')" class="px-2.5 py-0.5 rounded font-medium text-slate-400 hover:text-white transition text-[10px]">
                    Apenas Eleitos
                  </button>
                </div>
              </div>
            </div>

            <div id="ver-list" class="space-y-1.5 overflow-y-auto max-h-[360px] custom-scrollbar pr-1 flex-1"></div>
          </div>

        </div>

        <!-- SEÇÃO 2026: PRESIDENTE, GOVERNADOR & DEPUTADOS -->
        <div id="container-ano-2026" class="hidden flex flex-col gap-4 flex-1">
          
          <!-- CARD PRESIDENTE 2026 -->
          <div class="glass-card p-4">
            <div class="flex items-center justify-between mb-3 border-b border-white/[0.06] pb-2">
              <div class="flex items-center gap-2">
                <span class="w-2 h-2 rounded-full bg-rose-400"></span>
                <h3 class="font-display font-bold text-sm text-white">Presidente da República (2026)</h3>
              </div>
              <span class="text-[10px] font-mono text-slate-400 uppercase font-bold">2º Turno Oficial</span>
            </div>

            <!-- Disputa 2º Turno -->
            <div class="grid grid-cols-2 gap-3 mb-3" id="pres-top2-cards"></div>

            <!-- 1º Turno Detalhado -->
            <div class="mt-2 pt-2 border-t border-white/[0.06]">
              <div class="text-[10px] font-display font-bold text-slate-400 uppercase tracking-wider mb-1.5">1º Turno (Histórico na Região)</div>
              <div id="pres-t1-list" class="space-y-1 text-xs"></div>
            </div>
          </div>

          <!-- CARD DEPUTADO ESTADUAL -->
          <div class="glass-card p-4 flex-1 flex flex-col">
            <div class="flex flex-wrap items-center justify-between gap-2 mb-3 border-b border-white/[0.06] pb-2">
              <div class="flex items-center gap-2">
                <span class="w-2 h-2 rounded-full bg-emerald-400"></span>
                <h3 class="font-display font-bold text-sm text-white">Deputado Estadual (2026)</h3>
              </div>

              <!-- Seletor: Todos vs Apenas Eleitos -->
              <div class="flex items-center gap-1.5">
                <span id="badge-de-total" class="text-[10px] font-mono text-emerald-300 font-bold bg-emerald-500/20 px-2 py-0.5 rounded-full border border-emerald-500/30">
                  Redutos Locais
                </span>
                <div class="flex items-center bg-black/40 p-0.5 rounded-lg border border-white/[0.08]">
                  <button id="btn-filter-de-todos" onclick="setFiltroEleitos('de', 'todos')" class="px-2.5 py-0.5 rounded font-bold bg-emerald-600/30 text-emerald-200 border border-emerald-500/40 transition text-[10px]">
                    Todos
                  </button>
                  <button id="btn-filter-de-eleitos" onclick="setFiltroEleitos('de', 'eleitos')" class="px-2.5 py-0.5 rounded font-medium text-slate-400 hover:text-white transition text-[10px]">
                    Apenas Eleitos
                  </button>
                </div>
              </div>
            </div>

            <div id="de-list" class="space-y-1.5 overflow-y-auto max-h-[220px] custom-scrollbar pr-1 flex-1"></div>
          </div>

          <!-- CARD OUTROS CARGOS (Governador & Federal) -->
          <div class="glass-card p-4">
            <div class="flex items-center justify-between mb-3 border-b border-white/[0.06] pb-2">
              <div class="flex items-center gap-2">
                <span class="w-2 h-2 rounded-full bg-amber-400"></span>
                <h3 class="font-display font-bold text-sm text-white">Governador & Dep. Federal (2026)</h3>
              </div>
            </div>
            <div class="grid grid-cols-2 gap-3 text-xs">
              <div>
                <div class="text-[10px] font-display font-bold text-slate-400 uppercase tracking-wider mb-1">Governador Líder</div>
                <div id="gov-summary" class="bg-black/35 p-2.5 rounded-xl border border-white/[0.06] font-semibold text-white"></div>
              </div>
              <div>
                <div class="text-[10px] font-display font-bold text-slate-400 uppercase tracking-wider mb-1">Dep. Federal Líder</div>
                <div id="df-summary" class="bg-black/35 p-2.5 rounded-xl border border-white/[0.06] font-semibold text-white"></div>
              </div>
            </div>
          </div>

        </div>

      </div>

    </div>

  </section>

  <!-- ============================================================ -->
  <!-- 4. SEÇÃO: RANKING & INTELIGÊNCIA DOS 34 BAIRROS (#bairros)  -->
  <!-- ============================================================ -->
  <section id="bairros" class="max-w-7xl mx-auto px-4 sm:px-6 py-10 w-full border-t border-white/[0.06]">
    <div class="flex flex-wrap items-baseline justify-between gap-3 mb-6">
      <div>
        <span class="text-[11px] font-mono uppercase tracking-wider text-emerald-400 font-bold">// INTELIGÊNCIA TERRITORIAL DE BASE</span>
        <h2 class="font-display font-extrabold text-2xl sm:text-3xl text-white mt-1">Os 34 Bairros de Juazeiro do Norte</h2>
      </div>
      
      <!-- Filtro Rápido de Bairros -->
      <div class="flex items-center gap-2 w-full sm:w-auto">
        <input id="input-filtro-bairro-grid" type="text" placeholder="Filtrar bairro (ex: Pirajá, Frei Damião)..." 
               oninput="filtrarGridBairros(this.value)"
               class="bg-black/40 border border-white/[0.1] rounded-xl px-3.5 py-1.5 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-emerald-400/50 w-full sm:w-64">
      </div>
    </div>

    <!-- Grid dos 34 Bairros -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4" id="grid-34-bairros">
      <!-- Renderizado via JS -->
    </div>
  </section>

  <!-- ============================================================ -->
  <!-- 5. SEÇÃO: O DUELO EXECUTIVO (#duelo)                         -->
  <!-- ============================================================ -->
  <section id="duelo" class="max-w-7xl mx-auto px-4 sm:px-6 py-10 w-full border-t border-white/[0.06]">
    <div class="flex flex-wrap items-baseline justify-between gap-2 mb-6">
      <div>
        <span class="text-[11px] font-mono uppercase tracking-wider text-sky-400 font-bold">// COMPARATIVO EXECUTIVO</span>
        <h2 class="font-display font-extrabold text-2xl sm:text-3xl text-white mt-1">O Duelo pelo Poder em Juazeiro</h2>
      </div>
      <p class="text-xs text-slate-400 max-w-md">Comparativo direto da votação majoritária de 2024 (Prefeitura) e 2026 (Presidência) na cidade.</p>
    </div>

    <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
      
      <!-- Card Disputa 2024 -->
      <div class="glass-card p-6 card-light-bar">
        <div class="flex items-center justify-between mb-4">
          <span class="px-2.5 py-1 rounded-full bg-sky-500/15 text-sky-300 border border-sky-400/30 text-xs font-mono font-bold">
            MUNICIPAL 2024 &bull; 1º TURNO DEFINITIVO
          </span>
          <span class="text-xs font-mono text-slate-400">156.883 votos válidos</span>
        </div>

        <div class="space-y-4">
          <!-- Glêdson -->
          <div>
            <div class="flex items-center justify-between mb-1.5">
              <div class="flex items-center gap-2">
                <span class="w-6 h-6 rounded-md bg-sky-500 text-white font-mono font-bold text-xs flex items-center justify-center">20</span>
                <span class="font-display font-bold text-white text-sm">GLÊDSON BEZERRA (PODE)</span>
                <span class="px-1.5 py-0.5 rounded text-[9px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">ELEITO</span>
              </div>
              <span class="font-mono font-extrabold text-sky-300 text-sm">83.504 (53,2%)</span>
            </div>
            <div class="w-full bg-white/[0.06] rounded-full h-2.5 overflow-hidden">
              <div class="bg-gradient-to-r from-sky-500 to-cyan-400 h-full rounded-full" style="width: 53.2%"></div>
            </div>
          </div>

          <!-- Fernando Santana -->
          <div>
            <div class="flex items-center justify-between mb-1.5">
              <div class="flex items-center gap-2">
                <span class="w-6 h-6 rounded-md bg-rose-600 text-white font-mono font-bold text-xs flex items-center justify-center">13</span>
                <span class="font-display font-bold text-slate-200 text-sm">FERNANDO SANTANA (PT)</span>
              </div>
              <span class="font-mono font-extrabold text-rose-300 text-sm">72.046 (45,9%)</span>
            </div>
            <div class="w-full bg-white/[0.06] rounded-full h-2.5 overflow-hidden">
              <div class="bg-gradient-to-r from-rose-600 to-red-400 h-full rounded-full" style="width: 45.9%"></div>
            </div>
          </div>

          <!-- Sued Carvalho -->
          <div>
            <div class="flex items-center justify-between mb-1 text-xs">
              <span class="text-slate-400">80 &bull; Sued Carvalho (UP)</span>
              <span class="font-mono text-slate-300">1.258 (0,8%)</span>
            </div>
            <div class="w-full bg-white/[0.06] rounded-full h-1.5 overflow-hidden">
              <div class="bg-pink-500 h-full rounded-full" style="width: 0.8%"></div>
            </div>
          </div>
        </div>

        <div class="mt-5 pt-3 border-t border-white/[0.06] flex items-center justify-between text-xs text-slate-400">
          <span>Diferença pró-Glêdson:</span>
          <span class="font-mono font-bold text-emerald-400">+11.458 votos (+7,3%)</span>
        </div>
      </div>

      <!-- Card Disputa 2026 -->
      <div class="glass-card p-6 card-light-bar">
        <div class="flex items-center justify-between mb-4">
          <span class="px-2.5 py-1 rounded-full bg-rose-500/15 text-rose-300 border border-rose-400/30 text-xs font-mono font-bold">
            GERAL 2026 &bull; 2º TURNO PRESIDENCIAL
          </span>
          <span class="text-xs font-mono text-slate-400">153.392 votos válidos</span>
        </div>

        <div class="space-y-4">
          <!-- Lula -->
          <div>
            <div class="flex items-center justify-between mb-1.5">
              <div class="flex items-center gap-2">
                <span class="w-6 h-6 rounded-md bg-red-600 text-white font-mono font-bold text-xs flex items-center justify-center">13</span>
                <span class="font-display font-bold text-white text-sm">LUIZ INÁCIO LULA DA SILVA (PT)</span>
                <span class="px-1.5 py-0.5 rounded text-[9px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">ELEITO</span>
              </div>
              <span class="font-mono font-extrabold text-red-300 text-sm">100.864 (65,8%)</span>
            </div>
            <div class="w-full bg-white/[0.06] rounded-full h-2.5 overflow-hidden">
              <div class="bg-gradient-to-r from-red-600 to-rose-400 h-full rounded-full" style="width: 65.8%"></div>
            </div>
          </div>

          <!-- Bolsonaro -->
          <div>
            <div class="flex items-center justify-between mb-1.5">
              <div class="flex items-center gap-2">
                <span class="w-6 h-6 rounded-md bg-emerald-600 text-white font-mono font-bold text-xs flex items-center justify-center">22</span>
                <span class="font-display font-bold text-slate-200 text-sm">JAIR MESSIAS BOLSONARO (PL)</span>
              </div>
              <span class="font-mono font-extrabold text-emerald-300 text-sm">52.528 (34,2%)</span>
            </div>
            <div class="w-full bg-white/[0.06] rounded-full h-2.5 overflow-hidden">
              <div class="bg-gradient-to-r from-emerald-600 to-green-400 h-full rounded-full" style="width: 34.2%"></div>
            </div>
          </div>

          <!-- 1º Turno Destaques -->
          <div class="pt-1 text-xs text-slate-400 flex justify-between">
            <span>Ciro Gomes no 1º T: <strong class="text-white font-mono">11.765</strong> (7,8%)</span>
            <span>Simone Tebet no 1º T: <strong class="text-white font-mono">2.880</strong> (1,9%)</span>
          </div>
        </div>

        <div class="mt-5 pt-3 border-t border-white/[0.06] flex items-center justify-between text-xs text-slate-400">
          <span>Vantagem pró-Lula na cidade:</span>
          <span class="font-mono font-bold text-rose-400">+48.336 votos (+31,6%)</span>
        </div>
      </div>

    </div>
  </section>

  <!-- ============================================================ -->
  <!-- 6. SEÇÃO: BANCADA ELEITA (21 VEREADORES & ALECE) (#eleitos)  -->
  <!-- ============================================================ -->
  <section id="eleitos" class="max-w-7xl mx-auto px-4 sm:px-6 py-10 w-full border-t border-white/[0.06]">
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
  </section>

  <!-- ============================================================ -->
  <!-- 7. SEÇÃO: OS 5 MACROSETORES TERRITORIAIS (#macrosetores)     -->
  <!-- ============================================================ -->
  <section id="macrosetores" class="max-w-7xl mx-auto px-4 sm:px-6 py-10 w-full border-t border-white/[0.06]">
    <div class="flex flex-wrap items-baseline justify-between gap-2 mb-6">
      <div>
        <span class="text-[11px] font-mono uppercase tracking-wider text-purple-400 font-bold">// DIVISÃO TERRITORIAL ESTRATÉGICA</span>
        <h2 class="font-display font-extrabold text-2xl sm:text-3xl text-white mt-1">Os 5 Macrosetores de Juazeiro do Norte</h2>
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
      <span class="text-slate-400 font-medium">Juazeiro do Norte (CE) &bull; Inteligência Eleitoral Oficial TRE-CE &bull; Base 674 seções</span>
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
    // DADOS INJETADOS
    const DATA = __DATA_JSON__;
    const CARTO_KEY = "cb1_4ujj_1_c9621ddb0ec90c4fddd3ff22";

    // ESTADO GLOBAL
    let map = null;
    let currentAno = 2024;
    let currentCargoView = 'pref'; // Em 2024: 'pref' | 'ver'. Em 2026: 'pres' | 'de' | 'gov' | 'df'
    let currentTerritorioMode = 'setores'; // 'setores' | 'bairros' | 'zonas' | 'none'
    let selectedColegio = null;
    let selectedTerritorio = null;
    let filtroEleitosVer = 'todos'; // 'todos' | 'eleitos'
    let filtroEleitosDe = 'todos';  // 'todos' | 'eleitos'
    let markersLayer = null;
    let regionsLayer = null;
    let markersMap = {};

    // Cores dos Candidatos para as bolinhas
    function getCandidateColor(num) {
      if (num === 20) return "#0284c7"; // Glêdson / Podemos (Azul Royal)
      if (num === 13) return "#dc2626"; // Fernando Santana / Lula / Elmano / PT (Vermelho)
      if (num === 22) return "#16a34a"; // Bolsonaro / PL (Verde)
      if (num === 80) return "#be185d"; // Sued Carvalho / UP (Rosa Escuro)
      if (num === 29) return "#b45309"; // PCO (Marrom)
      
      const prefix = parseInt(String(num).substring(0, 2), 10);
      switch(prefix) {
        case 13: return "#dc2626"; // PT (Vermelho)
        case 22: return "#16a34a"; // PL (Verde)
        case 23: return "#db2777"; // Cidadania (Zé Lucas / Sandra Cavalcante - Magenta)
        case 44: return "#1d4ed8"; // União Brasil (Capitão Wagner / Dayany - Azul Escuro)
        case 15: return "#059669"; // MDB (David de Raimundão / Yury do Paredão - Verde)
        case 45: return "#2563eb"; // PSDB (Felipe Mikael / Ciro - Azul)
        case 55: return "#0d9488"; // PSD (Dr. Benjamim / Ewerton / Luiz Gastão - Teal)
        case 12: return "#d97706"; // PDT (Roberto Cláudio - Âmbar)
        case 40: return "#ea580c"; // PSB (Jullian - Laranja)
        case 36: return "#9333ea"; // AGIR (Roxo)
        case 10: return "#0284c7"; // Republicanos (Azul)
        case 11: return "#0284c7"; // PP (Azul Claro)
        case 70: return "#ca8a04"; // Avante (Amarelo)
        case 27: return "#4f46e5"; // DC (Índigo)
        case 25: return "#ca8a04"; // PRD (Amarelo Ouro)
        case 14: return "#7c3aed"; // MISSÃO (Violeta)
        default: return "#475569";
      }
    }

    function initMap() {
      const jnCenter = [-7.215, -39.315];
      map = L.map('map', {
        center: jnCenter,
        zoom: 13,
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

      renderTerritorioLayer();
      renderMapMarkers();
      renderGrid34Bairros();
      renderBancadaEleita();
      renderMacrosetoresCards();

      setTimeout(() => {
        if (map) map.invalidateSize();
      }, 250);
    }

    // 1. RENDERIZAR CAMADA TERRITORIAL (5 Macrosetores, 34 Bairros ou Zonas TRE)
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

      if (!geoData) {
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
          const titulo = isBairro ? p.nome : p.nome;

          layer.bindTooltip(`
            <div style="font-family:'Plus Jakarta Sans',sans-serif;font-size:12px;line-height:1.4;">
              <strong style="color:#ffffff;font-size:13px;font-family:'Space Grotesk',sans-serif;">${titulo}</strong><br>
              <span style="color:#94a3b8;">${p.qtd_colegios} colégios &bull; ${p.eleitores.toLocaleString('pt-BR')} eleitores</span><br>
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
        legendTitle.textContent = "34 Bairros Territoriais";
        legendContent.innerHTML = `
          <div class="text-[11px] text-slate-300">
            Exibindo a divisão oficial por bairros e área distrital.
          </div>
          <div class="border-t border-white/[0.08] pt-1.5 mt-1 text-[10px] text-emerald-300 font-semibold">
            Toque em qualquer bairro para abrir seus votos
          </div>
        `;
      } else if (currentTerritorioMode === 'setores') {
        legendTitle.textContent = "5 Macrosetores Territoriais";
        legendContent.innerHTML = `
          <div class="grid grid-cols-2 gap-x-3 gap-y-1 text-[11px]">
            <span class="flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full bg-cyan-400 border border-cyan-300 inline-block shadow-[0_0_6px_#22d3ee]"></span> Centro / Histórico</span>
            <span class="flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full bg-purple-400 border border-purple-300 inline-block shadow-[0_0_6px_#c084fc]"></span> Leste / Pirajá</span>
            <span class="flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full bg-emerald-400 border border-emerald-300 inline-block shadow-[0_0_6px_#34d399]"></span> Sul / Lagoa Seca</span>
            <span class="flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full bg-amber-400 border border-amber-300 inline-block shadow-[0_0_6px_#fbbf24]"></span> Norte / Horto</span>
            <span class="flex items-center gap-1.5 col-span-2"><span class="w-2.5 h-2.5 rounded-full bg-rose-400 border border-rose-300 inline-block shadow-[0_0_6px_#fb7185]"></span> Zona Rural / Distritos</span>
          </div>
          <div class="border-t border-white/[0.08] pt-1.5 mt-1 text-[10px] text-sky-300 font-semibold">
            Toque em um setor para ver o apanhado geral da região
          </div>
        `;
      } else if (currentTerritorioMode === 'zonas') {
        legendTitle.textContent = "Zonas Eleitorais (Oficial TRE-CE)";
        legendContent.innerHTML = `
          <div class="flex flex-col gap-1.5 text-[11px]">
            <span class="flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full bg-cyan-400 border border-cyan-300 inline-block shadow-[0_0_6px_#22d3ee]"></span> <strong>28ª Zona</strong> (Oeste/Centro &bull; 81k)</span>
            <span class="flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full bg-purple-400 border border-purple-300 inline-block shadow-[0_0_6px_#c084fc]"></span> <strong>119ª Zona</strong> (Leste/Sul &bull; 117k)</span>
          </div>
          <div class="border-t border-white/[0.08] pt-1.5 mt-1 text-[10px] text-purple-300 font-semibold">
            Toque em uma zona para ver o apanhado geral da região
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

    // 2. RENDERIZAR AS BOLINHAS COM O NÚMERO DO CANDIDATO
    function renderMapMarkers() {
      if (!markersLayer) return;
      markersLayer.clearLayers();
      markersMap = {};

      DATA.colegios.forEach(col => {
        let topItem = null;
        let cargoLabel = "Líder na escola";

        if (currentAno === 2024) {
          if (currentCargoView === 'ver') {
            topItem = col.top_ver_24;
            cargoLabel = "Vereador mais votado";
          } else {
            topItem = col.top_pref_24;
            cargoLabel = "Prefeito mais votado";
          }
        } else {
          if (currentCargoView === 'de') {
            topItem = col.top_de_26;
            cargoLabel = "Dep. Estadual mais votado";
          } else if (currentCargoView === 'gov') {
            topItem = col.top_gov_26;
            cargoLabel = "Governador mais votado";
          } else if (currentCargoView === 'df') {
            topItem = col.top_df_26;
            cargoLabel = "Dep. Federal mais votado";
          } else {
            topItem = col.top_pres_26;
            cargoLabel = "Presidente mais votado";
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
          <div class="cand-badge ${isSelected ? 'selected' : ''}" style="
            background: ${cor};
            width: ${width}px;
            height: ${height}px;
            border-radius: ${radius}px;
            font-size: ${fontSize}px;
          ">
            ${num}
          </div>
        `;

        const icon = L.divIcon({
          className: 'cand-div-icon',
          html: badgeHtml,
          iconSize: [width, height],
          iconAnchor: [width / 2, height / 2]
        });

        const marker = L.marker([col.lat, col.lon], { icon: icon });

        const tooltip = `
          <div style="font-family:'Plus Jakarta Sans',sans-serif;font-size:11px;line-height:1.4;">
            <strong style="color:#ffffff;font-size:12px;font-family:'Space Grotesk',sans-serif;">${col.nm}</strong><br>
            <span style="color:#94a3b8;">${col.b} &bull; ${col.reg} (Zona ${col.z})</span><br>
            <div style="border-top:1px solid rgba(255,255,255,0.1);margin-top:5px;padding-top:5px;">
              <span style="color:#38bdf8;font-weight:700;">${cargoLabel}:</span><br>
              <strong>${candNome}</strong>: <span style="color:#34d399;font-weight:700;font-family:'JetBrains Mono',monospace;">${votos.toLocaleString('pt-BR')} votos</span>
            </div>
            <em style="color:#38bdf8;font-size:10px;">Toque para abrir todos os votos</em>
          </div>
        `;
        marker.bindTooltip(tooltip, { className: 'custom-tooltip', sticky: true });

        marker.on('click', (e) => {
          L.DomEvent.stopPropagation(e);
          selecionarColegio(col.k);
        });

        markersLayer.addLayer(marker);
        markersMap[col.k] = marker;
      });
    }

    function resetMapView() {
      if (map) map.setView([-7.215, -39.315], 13);
    }

    function setAno(ano) {
      currentAno = ano;
      const activeYear = "px-3.5 py-1.5 rounded-lg text-xs font-bold transition-all bg-gradient-to-r from-sky-500/25 to-indigo-500/25 text-white border border-sky-400/35 shadow-[0_0_15px_rgba(56,189,248,0.25)]";
      const inactiveYear = "px-3.5 py-1.5 rounded-lg text-xs font-medium transition-all text-slate-400 hover:text-white hover:bg-white/[0.04]";

      document.getElementById('btn-ano-2024').className = ano === 2024 ? activeYear : inactiveYear;
      document.getElementById('btn-ano-2026').className = ano === 2026 ? activeYear : inactiveYear;

      if (ano === 2024) {
        document.getElementById('cargos-bar-2024').classList.remove('hidden');
        document.getElementById('cargos-bar-2026').classList.add('hidden');
        currentCargoView = 'pref';
      } else {
        document.getElementById('cargos-bar-2024').classList.add('hidden');
        document.getElementById('cargos-bar-2026').classList.remove('hidden');
        currentCargoView = 'pres';
      }
      updateCargoButtonsUI();

      renderBoletim();
      renderMapMarkers();
      renderBancadaEleita();
    }

    function setCargoView(view) {
      currentCargoView = view;
      updateCargoButtonsUI();
      renderMapMarkers();
    }

    function updateCargoButtonsUI() {
      const activeBtn = "px-3 py-1 rounded-lg text-xs font-bold bg-sky-500/20 text-sky-300 border border-sky-400/40 transition shadow-[0_0_12px_rgba(56,189,248,0.25)]";
      const inactiveBtn = "px-3 py-1 rounded-lg text-xs font-medium text-slate-400 hover:text-white transition";

      // 2024
      const btnPref = document.getElementById('btn-cargo-pref');
      const btnVer = document.getElementById('btn-cargo-ver');
      if (btnPref && btnVer) {
        btnPref.className = currentCargoView === 'pref' ? activeBtn : inactiveBtn;
        btnVer.className = currentCargoView === 'ver' ? activeBtn : inactiveBtn;
      }

      // 2026
      const btnPres = document.getElementById('btn-cargo-pres');
      const btnDe = document.getElementById('btn-cargo-de');
      const btnGov = document.getElementById('btn-cargo-gov');
      const btnDf = document.getElementById('btn-cargo-df');
      if (btnPres && btnDe && btnGov && btnDf) {
        btnPres.className = currentCargoView === 'pres' ? activeBtn : inactiveBtn;
        btnDe.className = currentCargoView === 'de' ? activeBtn : inactiveBtn;
        btnGov.className = currentCargoView === 'gov' ? activeBtn : inactiveBtn;
        btnDf.className = currentCargoView === 'df' ? activeBtn : inactiveBtn;
      }
    }

    function setFiltroEleitos(cargo, modo) {
      const activeFilter = "px-2.5 py-0.5 rounded font-bold bg-emerald-600/30 text-emerald-200 border border-emerald-500/40 transition text-[10px]";
      const inactiveFilter = "px-2.5 py-0.5 rounded font-medium text-slate-400 hover:text-white transition text-[10px]";

      if (cargo === 'ver') {
        filtroEleitosVer = modo;
        document.getElementById('btn-filter-ver-todos').className = modo === 'todos' ? activeFilter : inactiveFilter;
        document.getElementById('btn-filter-ver-eleitos').className = modo === 'eleitos' ? activeFilter : inactiveFilter;
        renderBoletim2024();
      } else if (cargo === 'de') {
        filtroEleitosDe = modo;
        document.getElementById('btn-filter-de-todos').className = modo === 'todos' ? activeFilter : inactiveFilter;
        document.getElementById('btn-filter-de-eleitos').className = modo === 'eleitos' ? activeFilter : inactiveFilter;
        renderBoletim2026();
      }
    }

    function onBuscaColegio(termo) {
      termo = termo.toUpperCase();
      if (!termo) {
        renderMapMarkers();
        return;
      }
      
      // Busca primeiro por Bairro
      const bairroMatch = DATA.ranking_bairros.find(b => b.nome.toUpperCase().includes(termo));
      if (bairroMatch) {
        focarBairroNoMapa(bairroMatch.nome);
        return;
      }

      // Busca por Colégio
      const match = DATA.colegios.find(c => c.nm.toUpperCase().includes(termo) || c.b.toUpperCase().includes(termo));
      if (match) {
        selecionarColegio(match.k);
        if (map) map.flyTo([match.lat, match.lon], 16, { duration: 1.2 });
      }
    }

    // 4. SELEÇÃO DE TERRITÓRIO (MACROSETOR, BAIRRO OU ZONA TRE)
    function selecionarTerritorio(props) {
      selectedTerritorio = props;
      selectedColegio = null;

      let tipoLabel = 'Macrosetor Territoral';
      if (props.tipo === 'bairro') tipoLabel = 'Bairro Oficial (Juazeiro do Norte)';
      else if (props.tipo === 'zona_tre') tipoLabel = 'Zona Eleitoral (TRE-CE)';

      const cor = props.cor || '#38bdf8';

      const badgeTipo = document.getElementById('badge-tipo');
      badgeTipo.textContent = tipoLabel;
      badgeTipo.style.background = cor + '25';
      badgeTipo.style.color = cor;
      badgeTipo.style.borderColor = cor + '55';
      badgeTipo.style.boxShadow = '0 0 12px ' + cor + '33';

      document.getElementById('badge-zona').textContent = props.qtd_colegios + " Colégios Mapeados";
      document.getElementById('local-nome').textContent = props.nome;
      
      let bairrosStr;
      if (props.tipo === 'bairro') {
        bairrosStr = `Região: ${props.macrosetor} • Abrangência de ${props.qtd_colegios} colégio(s)`;
      } else {
        bairrosStr = props.bairros && props.bairros.length > 0 
          ? "Bairros: " + props.bairros.join(', ')
          : "Área de abrangência distrital e rural";
      }

      document.getElementById('local-bairro').textContent = bairrosStr;
      document.getElementById('local-endereco').textContent = "Apanhado consolidado da região • Toque em um colégio específico para detalhar a escola";
      
      document.getElementById('local-eleitores').textContent = props.eleitores.toLocaleString('pt-BR');
      document.getElementById('local-secoes').textContent = props.secoes + " seções ativas";
      document.getElementById('btn-voltar-cidade').classList.remove('hidden');

      renderTerritorioLayer();
      renderMapMarkers();
      renderBoletim();
    }

    function focarSetorNoMapa(nomeSetor) {
      setTerritorioMode('setores');
      const match = DATA.territorios_setores.features.find(f => f.properties.nome === nomeSetor);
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
      const match = DATA.territorios_bairros.features.find(f => f.properties.bairro_puro.toUpperCase() === nomeBairro.toUpperCase() || f.properties.nome.toUpperCase().includes(nomeBairro.toUpperCase()));
      if (match) {
        selecionarTerritorio(match.properties);
        document.getElementById('mapa').scrollIntoView({ behavior: 'smooth' });
        if (match.properties.center && map) {
          map.flyTo(match.properties.center, 15, { duration: 1.2 });
        }
      }
    }

    // 5. SELEÇÃO DE COLÉGIO INDIVIDUAL
    function selecionarColegio(key) {
      const col = DATA.colegios.find(c => c.k === key);
      if (!col) return;
      selectedColegio = col;
      selectedTerritorio = null;

      const badgeTipo = document.getElementById('badge-tipo');
      badgeTipo.textContent = "Unidade Escolar Selecionada";
      badgeTipo.style.background = "rgba(168, 85, 247, 0.18)";
      badgeTipo.style.color = "#c084fc";
      badgeTipo.style.borderColor = "rgba(168, 85, 247, 0.4)";
      badgeTipo.style.boxShadow = "0 0 12px rgba(168, 85, 247, 0.25)";

      document.getElementById('badge-zona').textContent = "Zona " + col.z;
      document.getElementById('local-nome').textContent = col.nm;
      document.getElementById('local-bairro').textContent = col.b + " • " + col.reg;
      document.getElementById('local-endereco').textContent = col.end || "Endereço não cadastrado";
      document.getElementById('local-eleitores').textContent = col.el === 0 ? "Especial (TTE)" : col.el.toLocaleString('pt-BR');
      document.getElementById('local-secoes').textContent = col.sec + " seções ativas";
      document.getElementById('btn-voltar-cidade').classList.remove('hidden');

      renderTerritorioLayer();
      renderMapMarkers();
      renderBoletim();
    }

    // 6. DESMARCAR SELEÇÃO E VOLTAR À CIDADE TODA
    function desmarcarTudo() {
      selectedColegio = null;
      selectedTerritorio = null;

      const badgeTipo = document.getElementById('badge-tipo');
      badgeTipo.textContent = "Visão Geral Consolidada";
      badgeTipo.style.background = "rgba(56, 189, 248, 0.15)";
      badgeTipo.style.color = "#38bdf8";
      badgeTipo.style.borderColor = "rgba(56, 189, 248, 0.3)";
      badgeTipo.style.boxShadow = "0 0 12px rgba(56, 189, 248, 0.2)";

      document.getElementById('badge-zona').textContent = "Juazeiro do Norte";
      document.getElementById('local-nome').textContent = "Resultado Geral da Cidade (109 Colégios)";
      document.getElementById('local-bairro').textContent = "Todos os 34 Bairros Mapeados";
      document.getElementById('local-endereco').textContent = "Toque em qualquer setor no mapa para ver seu apanhado geral ou em uma escola para abrir seu boletim";
      document.getElementById('local-eleitores').textContent = "196.199";
      document.getElementById('local-secoes').textContent = "674 seções";
      document.getElementById('btn-voltar-cidade').classList.add('hidden');

      renderTerritorioLayer();
      renderMapMarkers();
      renderBoletim();
    }

    // 7. RENDERIZAR O BOLETIM COMPLETO (Cidade, Setor, Bairro ou Colégio)
    function renderBoletim() {
      if (currentAno === 2024) {
        document.getElementById('container-ano-2024').classList.remove('hidden');
        document.getElementById('container-ano-2026').classList.add('hidden');
        renderBoletim2024();
      } else {
        document.getElementById('container-ano-2024').classList.add('hidden');
        document.getElementById('container-ano-2026').classList.remove('hidden');
        renderBoletim2026();
      }
    }

    function renderBoletim2024() {
      let prefData, verData;

      if (selectedColegio) {
        prefData = selectedColegio.v24.pref;
        verData = selectedColegio.v24.ver;
      } else if (selectedTerritorio) {
        prefData = selectedTerritorio.v24.pref;
        verData = selectedTerritorio.v24.ver;
      } else {
        prefData = DATA.geral_2024.pref;
        verData = DATA.geral_2024.ver;
      }

      // PREFEITO
      const top2Container = document.getElementById('pref-top2-cards');
      const outrosContainer = document.getElementById('pref-outros-list');
      top2Container.innerHTML = '';
      outrosContainer.innerHTML = '';

      const totalVotosPref = prefData.reduce((acc, cur) => acc + cur[2], 0) || 1;

      // Identifica 20 (Glêdson) e 13 (Fernando Santana)
      const cand20 = prefData.find(c => c[0] === 20) || [20, "GLÊDSON BEZERRA – PODE", 0];
      const cand13 = prefData.find(c => c[0] === 13) || [13, "FERNANDO SANTANA – PT", 0];
      const candsPrincipais = [cand20, cand13];

      candsPrincipais.forEach(cand => {
        const num = cand[0];
        const nome = cand[1];
        const votos = cand[2];
        const pct = ((votos / totalVotosPref) * 100).toFixed(1);
        const isGledson = num === 20;
        
        const cardBg = isGledson 
          ? "from-sky-950/40 via-slate-900/60 to-slate-950/80 border-sky-500/30 hover:border-sky-400/50" 
          : "from-rose-950/40 via-slate-900/60 to-slate-950/80 border-rose-500/30 hover:border-rose-400/50";
        const badgeBg = isGledson ? "bg-sky-500/20 text-sky-300 border-sky-400/40" : "bg-rose-500/20 text-rose-300 border-rose-400/40";
        const progressFill = isGledson ? "bg-gradient-to-r from-sky-500 to-cyan-400" : "bg-gradient-to-r from-rose-500 to-red-400";
        const corVotos = isGledson ? "text-sky-300" : "text-rose-300";

        const card = document.createElement('div');
        card.className = `p-3.5 rounded-xl border bg-gradient-to-b ${cardBg} backdrop-blur-md flex flex-col justify-between transition-all duration-300 shadow-lg`;
        card.innerHTML = `
          <div>
            <div class="flex items-center justify-between mb-2">
              <span class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold border ${badgeBg}">
                Nº ${num}
              </span>
              <span class="text-xs font-mono font-bold text-white tracking-wider">${pct}%</span>
            </div>
            <div class="font-display font-bold text-white text-xs truncate" title="${nome}">${nome}</div>
          </div>
          <div class="mt-3 pt-2 border-t border-white/[0.06]">
            <div class="flex items-baseline justify-between mb-1.5">
              <span class="text-[10px] text-slate-400 uppercase tracking-wider font-medium">Votos na Região</span>
              <span class="text-sm font-mono font-extrabold ${corVotos}">${votos.toLocaleString('pt-BR')}</span>
            </div>
            <div class="w-full bg-white/[0.06] rounded-full h-1.5 overflow-hidden">
              <div class="${progressFill} h-full rounded-full transition-all duration-500" style="width: ${pct}%"></div>
            </div>
          </div>
        `;
        top2Container.appendChild(card);
      });

      // Outros candidatos a prefeito
      prefData.filter(c => c[0] !== 20 && c[0] !== 13).forEach(cand => {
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

      // VEREADORES (Com Tag ELEITO / NÃO ELEITO e Filtro)
      const verList = document.getElementById('ver-list');
      verList.innerHTML = '';
      
      let verListToShow = verData;
      if (filtroEleitosVer === 'eleitos') {
        verListToShow = verData.filter(c => DATA.eleitos_ver.includes(c[0]));
      }

      const escopoTxt = selectedColegio ? "na escola" : (selectedTerritorio ? "na região" : "na cidade");
      const filtroTxt = filtroEleitosVer === 'eleitos' ? "eleitos " : "candidatos ";
      document.getElementById('badge-ver-total').textContent = verListToShow.length + " " + filtroTxt + escopoTxt;

      if (verListToShow.length === 0) {
        verList.innerHTML = '<div class="text-xs text-slate-500 italic p-4 text-center">Nenhum vereador eleito obteve votos registrados nesta unidade.</div>';
      }

      const maxVotesVer = verListToShow[0] ? verListToShow[0][2] : 1;

      verListToShow.forEach((cand, idx) => {
        const [num, nome, votos] = cand;
        const isEleito = DATA.eleitos_ver.includes(num);
        const cor = getCandidateColor(num);
        const relativePct = Math.min(100, Math.round((votos / maxVotesVer) * 100));

        const tagEleito = isEleito
          ? `<span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[9px] font-bold uppercase tracking-wider bg-emerald-500/15 text-emerald-300 border border-emerald-500/35 shadow-[0_0_8px_rgba(16,185,129,0.2)] shrink-0">
               <span class="w-1 h-1 rounded-full bg-emerald-400"></span> ELEITO
             </span>`
          : `<span class="px-1.5 py-0.5 rounded-full text-[9px] font-medium uppercase tracking-wider bg-white/[0.03] text-slate-400 border border-white/[0.08] shrink-0">NÃO ELEITO</span>`;

        const el = document.createElement('div');
        el.className = `group relative p-2.5 rounded-xl border transition-all duration-200 text-xs overflow-hidden ${isEleito ? 'bg-emerald-950/20 border-emerald-500/25 hover:border-emerald-500/50 hover:bg-emerald-950/30' : 'bg-white/[0.02] border-white/[0.06] hover:border-white/[0.12] hover:bg-white/[0.04]'}`;
        el.innerHTML = `
          <div class="flex items-center justify-between gap-2 relative z-10">
            <div class="flex items-center gap-2 truncate pr-2">
              <span class="font-mono text-slate-500 text-[10px] w-5 text-right font-medium">#${String(idx + 1).padStart(2, '0')}</span>
              <span class="px-1.5 py-0.5 rounded-md text-[10px] font-mono font-bold text-white shrink-0 shadow-sm" style="background: ${cor}">${num}</span>
              <span class="font-semibold text-slate-200 truncate text-[11px] group-hover:text-white transition">${nome}</span>
              ${tagEleito}
            </div>
            <div class="shrink-0 text-right font-mono">
              <span class="font-bold text-white text-xs">${votos.toLocaleString('pt-BR')}</span>
              <span class="text-[9px] text-slate-500 ml-0.5">votos</span>
            </div>
          </div>
          <div class="absolute bottom-0 left-0 right-0 h-[2px] bg-white/[0.03]">
            <div class="h-full rounded-full transition-all duration-300 ${isEleito ? 'bg-emerald-400/40' : 'bg-sky-400/30'}" style="width: ${relativePct}%"></div>
          </div>
        `;
        verList.appendChild(el);
      });
    }

    function renderBoletim2026() {
      let p2Data, p1Data, deData, govData, dfData;

      if (selectedColegio) {
        p2Data = selectedColegio.v26.p2;
        p1Data = selectedColegio.v26.p1;
        deData = selectedColegio.v26.de;
        govData = selectedColegio.v26.gov;
        dfData = selectedColegio.v26.df;
      } else if (selectedTerritorio) {
        p2Data = selectedTerritorio.v26.p2;
        p1Data = selectedTerritorio.v26.p1;
        deData = selectedTerritorio.v26.de;
        govData = selectedTerritorio.v26.gov;
        dfData = selectedTerritorio.v26.df;
      } else {
        p2Data = DATA.geral_2026.p2;
        p1Data = DATA.geral_2026.p1;
        deData = DATA.geral_2026.de;
        govData = DATA.geral_2026.gov;
        dfData = DATA.geral_2026.df;
      }

      // PRESIDENTE 2º TURNO (Lula 13 vs Bolsonaro 22)
      const presContainer = document.getElementById('pres-top2-cards');
      presContainer.innerHTML = '';

      if (selectedColegio && p2Data.length === 0 && deData.length === 0) {
        presContainer.innerHTML = `
          <div class="col-span-2 bg-amber-500/10 border border-amber-500/30 rounded-xl p-3 text-xs text-amber-200">
            <div class="flex items-center gap-1.5 font-bold text-amber-300 mb-1">
              <span>⚠️</span> Seção Eleitoral inativa nesta eleição (2026)
            </div>
            <p class="text-[11px] text-slate-300 leading-relaxed">
              Esta unidade (${selectedColegio.nm}) é uma seção prisional especial que esteve ativa nas Eleições Municipais de 2024 (onde registrou 22 votos). Em 2026, a votação de custodiados foi concentrada na PIRC.
            </p>
            <button onclick="setAno(2024)" class="mt-2.5 px-3 py-1.5 bg-gradient-to-r from-sky-500/30 to-indigo-500/30 hover:from-sky-500/40 hover:to-indigo-500/40 border border-sky-400/40 text-white rounded-lg text-xs font-bold transition shadow flex items-center gap-1.5">
              🏛️ Ver Votação Deste Local em 2024 (Municipal) &rarr;
            </button>
          </div>
        `;
        document.getElementById('pres-t1-list').innerHTML = '<div class="text-[11px] text-slate-500 italic p-1">Sem registros nesta eleição.</div>';
        document.getElementById('de-list').innerHTML = '<div class="text-[11px] text-slate-500 italic p-3 text-center">Sem votos para deputado estadual registrados em 2026.</div>';
        document.getElementById('gov-summary').innerHTML = '<div class="text-[11px] text-slate-500 italic">Sem votos em 2026</div>';
        document.getElementById('df-summary').innerHTML = '<div class="text-[11px] text-slate-500 italic">Sem votos em 2026</div>';
        return;
      }

      const totalPres2 = p2Data.reduce((acc, cur) => acc + cur[2], 0) || 1;

      const candLula = p2Data.find(c => c[0] === 13) || [13, "LUIZ INÁCIO LULA DA SILVA – PT", 0];
      const candBolsonaro = p2Data.find(c => c[0] === 22) || [22, "JAIR MESSIAS BOLSONARO – PL", 0];

      [candLula, candBolsonaro].forEach(cand => {
        const num = cand[0];
        const nome = cand[1];
        const votos = cand[2];
        const pct = ((votos / totalPres2) * 100).toFixed(1);
        const isLula = num === 13;
        
        const cardBg = isLula 
          ? "from-rose-950/40 via-slate-900/60 to-slate-950/80 border-rose-500/30 hover:border-rose-400/50" 
          : "from-emerald-950/40 via-slate-900/60 to-slate-950/80 border-emerald-500/30 hover:border-emerald-400/50";
        const badgeBg = isLula ? "bg-rose-500/20 text-rose-300 border-rose-400/40" : "bg-emerald-500/20 text-emerald-300 border-emerald-400/40";
        const progressFill = isLula ? "bg-gradient-to-r from-red-600 to-rose-400" : "bg-gradient-to-r from-emerald-600 to-green-400";
        const corVotos = isLula ? "text-rose-300" : "text-emerald-300";

        const card = document.createElement('div');
        card.className = `p-3.5 rounded-xl border bg-gradient-to-b ${cardBg} backdrop-blur-md flex flex-col justify-between transition-all duration-300 shadow-lg`;
        card.innerHTML = `
          <div>
            <div class="flex items-center justify-between mb-2">
              <span class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold border ${badgeBg}">
                Nº ${num}
              </span>
              <span class="text-xs font-mono font-bold text-white tracking-wider">${pct}%</span>
            </div>
            <div class="font-display font-bold text-white text-xs truncate" title="${nome}">${nome}</div>
          </div>
          <div class="mt-3 pt-2 border-t border-white/[0.06]">
            <div class="flex items-baseline justify-between mb-1.5">
              <span class="text-[10px] text-slate-400 uppercase tracking-wider font-medium">Votos na Região</span>
              <span class="text-sm font-mono font-extrabold ${corVotos}">${votos.toLocaleString('pt-BR')}</span>
            </div>
            <div class="w-full bg-white/[0.06] rounded-full h-1.5 overflow-hidden">
              <div class="${progressFill} h-full rounded-full transition-all duration-500" style="width: ${pct}%"></div>
            </div>
          </div>
        `;
        presContainer.appendChild(card);
      });

      // PRESIDENTE 1º TURNO
      const presT1List = document.getElementById('pres-t1-list');
      presT1List.innerHTML = '';
      p1Data.slice(0, 4).forEach(cand => {
        const [num, nome, votos] = cand;
        const el = document.createElement('div');
        el.className = "flex items-center justify-between bg-black/30 p-1.5 rounded-lg border border-white/[0.06]";
        el.innerHTML = `
          <span class="text-slate-300 text-[11px] truncate"><strong class="font-mono text-slate-400">${num}</strong> &bull; ${nome}</span>
          <span class="font-mono font-bold text-white ml-2 text-xs">${votos.toLocaleString('pt-BR')}</span>
        `;
        presT1List.appendChild(el);
      });

      // DEPUTADO ESTADUAL (Com Tag ELEITO / NÃO ELEITO e Filtro)
      const deList = document.getElementById('de-list');
      deList.innerHTML = '';

      let deListToShow = deData;
      if (filtroEleitosDe === 'eleitos') {
        deListToShow = deData.filter(c => DATA.eleitos_de.includes(c[0]));
      }

      const escopoDeTxt = selectedColegio ? "na escola" : (selectedTerritorio ? "na região" : "na cidade");
      const filtroDeTxt = filtroEleitosDe === 'eleitos' ? "eleitos " : "candidatos ";
      document.getElementById('badge-de-total').textContent = deListToShow.length + " " + filtroDeTxt + escopoDeTxt;

      if (deListToShow.length === 0) {
        deList.innerHTML = '<div class="text-xs text-slate-500 italic p-4 text-center">Nenhum deputado estadual eleito com votos registrados nesta unidade.</div>';
      }

      const maxVotesDe = deListToShow[0] ? deListToShow[0][2] : 1;

      deListToShow.forEach((cand, idx) => {
        const [num, nome, votos] = cand;
        const isEleito = DATA.eleitos_de.includes(num);
        const cor = getCandidateColor(num);
        const relativePct = Math.min(100, Math.round((votos / maxVotesDe) * 100));

        const tagEleito = isEleito
          ? `<span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[9px] font-bold uppercase tracking-wider bg-emerald-500/15 text-emerald-300 border border-emerald-500/35 shadow-[0_0_8px_rgba(16,185,129,0.2)] shrink-0">
               <span class="w-1 h-1 rounded-full bg-emerald-400"></span> ELEITO
             </span>`
          : `<span class="px-1.5 py-0.5 rounded-full text-[9px] font-medium uppercase tracking-wider bg-white/[0.03] text-slate-400 border border-white/[0.08] shrink-0">NÃO ELEITO</span>`;

        const el = document.createElement('div');
        el.className = `group relative p-2.5 rounded-xl border transition-all duration-200 text-xs overflow-hidden ${isEleito ? 'bg-emerald-950/20 border-emerald-500/25 hover:border-emerald-500/50 hover:bg-emerald-950/30' : 'bg-white/[0.02] border-white/[0.06] hover:border-white/[0.12] hover:bg-white/[0.04]'}`;
        el.innerHTML = `
          <div class="flex items-center justify-between gap-2 relative z-10">
            <div class="flex items-center gap-2 truncate pr-2">
              <span class="font-mono text-slate-500 text-[10px] w-5 text-right font-medium">#${String(idx + 1).padStart(2, '0')}</span>
              <span class="px-1.5 py-0.5 rounded-md text-[10px] font-mono font-bold text-white shrink-0 shadow-sm" style="background: ${cor}">${num}</span>
              <span class="font-semibold text-slate-200 truncate text-[11px] group-hover:text-white transition">${nome}</span>
              ${tagEleito}
            </div>
            <div class="shrink-0 text-right font-mono">
              <span class="font-bold text-white text-xs">${votos.toLocaleString('pt-BR')}</span>
              <span class="text-[9px] text-slate-500 ml-0.5">votos</span>
            </div>
          </div>
          <div class="absolute bottom-0 left-0 right-0 h-[2px] bg-white/[0.03]">
            <div class="h-full rounded-full transition-all duration-300 ${isEleito ? 'bg-emerald-400/40' : 'bg-emerald-400/30'}" style="width: ${relativePct}%"></div>
          </div>
        `;
        deList.appendChild(el);
      });

      // GOVERNADOR E DEPUTADO FEDERAL
      const topGov = govData[0] || [null, 'Nenhum', 0];
      const topDf = dfData[0] || [null, 'Nenhum', 0];
      document.getElementById('gov-summary').innerHTML = `
        <div class="text-[11px] text-slate-200 truncate font-medium">${topGov[1]}</div>
        <div class="text-xs font-mono font-bold text-amber-400 mt-1">${topGov[2].toLocaleString('pt-BR')} votos</div>
      `;
      document.getElementById('df-summary').innerHTML = `
        <div class="text-[11px] text-slate-200 truncate font-medium">${topDf[1]}</div>
        <div class="text-xs font-mono font-bold text-sky-400 mt-1">${topDf[2].toLocaleString('pt-BR')} votos</div>
      `;
    }

    // 8. RENDERIZAR O GRID DOS 34 BAIRROS DE JUAZEIRO DO NORTE
    function renderGrid34Bairros(filtro = '') {
      const container = document.getElementById('grid-34-bairros');
      if (!container) return;
      container.innerHTML = '';

      let lista = DATA.ranking_bairros;
      if (filtro) {
        const termo = filtro.toUpperCase();
        lista = lista.filter(b => b.nome.toUpperCase().includes(termo) || b.macrosetor.toUpperCase().includes(termo));
      }

      lista.forEach((b, idx) => {
        const card = document.createElement('div');
        card.className = "glass-card p-4 flex flex-col justify-between border border-white/[0.08] hover:border-emerald-400/40 transition group cursor-pointer card-light-bar";
        card.onclick = () => focarBairroNoMapa(b.nome);

        card.innerHTML = `
          <div>
            <div class="flex items-center justify-between mb-2">
              <span class="px-2 py-0.5 rounded-full text-[9px] font-mono font-bold bg-white/[0.04] text-slate-300 border border-white/[0.08] uppercase">
                ${b.macrosetor.replace('& Novo Juazeiro', '').replace('& Triângulo', '').replace('& Pedrinhas', '').trim()}
              </span>
              <span class="font-mono text-[10px] text-slate-400 font-bold">${b.qtd_colegios} colégio(s) &bull; ${b.secoes} seções</span>
            </div>

            <div class="flex items-baseline justify-between gap-2">
              <h4 class="font-display font-extrabold text-white text-base tracking-tight group-hover:text-emerald-300 transition">
                ${b.nome}
              </h4>
              <span class="font-mono font-bold text-emerald-400 text-sm shrink-0">
                ${b.eleitores.toLocaleString('pt-BR')} <span class="text-[10px] font-normal text-slate-400">aptos</span>
              </span>
            </div>

            <!-- Dados Eleitorais do Bairro -->
            <div class="mt-3 pt-2.5 border-t border-white/[0.06] space-y-1.5 text-[11px]">
              
              <!-- Líder Prefeito 2024 -->
              <div class="flex items-center justify-between">
                <span class="text-slate-400">Prefeito (2024):</span>
                <span class="font-mono font-semibold ${b.win_pref_num === 20 ? 'text-sky-300' : 'text-rose-300'}">
                  ${b.win_pref_num === 20 ? 'Glêdson (20)' : (b.win_pref_num === 13 ? 'Fernando (13)' : b.win_pref_num)} &bull; ${b.win_pref_pct}%
                </span>
              </div>

              <!-- Líder Presidente 2026 -->
              <div class="flex items-center justify-between">
                <span class="text-slate-400">Presidente (2026):</span>
                <span class="font-mono font-semibold ${b.win_pres_num === 13 ? 'text-red-400' : 'text-emerald-400'}">
                  ${b.win_pres_num === 13 ? 'Lula (13)' : 'Bolsonaro (22)'} &bull; ${b.win_pres_pct}%
                </span>
              </div>

              <!-- Top Vereador no Bairro -->
              <div class="flex items-center justify-between truncate pt-0.5">
                <span class="text-slate-400 shrink-0">Top Vereador:</span>
                <span class="font-mono font-semibold text-purple-300 truncate ml-1 text-right" title="${b.top_ver_nome}">
                  ${b.top_ver_nome.split('–')[0].trim()} (${b.top_ver_votos}v)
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

    // 9. RENDERIZAR A BANCADA ELEITA (DINÂMICA: 2024 VEREADORES vs 2026 DEPUTADOS/SENADORES)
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

    // 10. RENDERIZAR OS 5 MACROSETORES
    function renderMacrosetoresCards() {
      const container = document.getElementById('grid-macrosetores-cards');
      if (!container) return;
      container.innerHTML = '';

      const setores = DATA.territorios_setores.features;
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
            <span class="font-mono text-xs font-extrabold text-sky-400">${p.eleitores.toLocaleString('pt-BR')} aptos</span>
            <span class="text-[10px] text-sky-400 group-hover:underline font-semibold">&rarr; Focar</span>
          </div>
        `;
        container.appendChild(card);
      });
    }

    // BOOT
    window.addEventListener('DOMContentLoaded', () => {
      initMap();
      desmarcarTudo();
    });
  </script>
</body>
</html>
"""
