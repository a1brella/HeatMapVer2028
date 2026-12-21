with open('scripts/build_dashboard.py', 'r', encoding='utf-8') as f:
    text = f.read()

idx_start = text.find('    # 2. Votos 2024')
idx_end = text.find('    # 4. Totais Gerais')

replacement = '''    # Mapa de Seção Eleitoral -> Colégio (Garante 100% dos votos de todas as seções)
    cur.execute("SELECT nr_zona, nr_secao, nr_local_votacao FROM locais_votacao")
    secao_map = {(r[0], r[1]): f"{r[0]}_{r[2]}" for r in cur.fetchall()}

    # 2. Votos 2024 por Colégio (agrupando por seção mapeada)
    v24_agg = {k: {"pref": {}, "ver": {}} for k in colegios}
    cur.execute("""
        SELECT nr_zona, nr_secao, ds_cargo, nr_votavel, nm_votavel, SUM(qt_votos) as total
        FROM votacao_secao_2024
        WHERE nr_votavel NOT IN (95, 96, 99)
        GROUP BY nr_zona, nr_secao, ds_cargo, nr_votavel, nm_votavel
    """)
    for z, sec, cargo, num, nome, tot in cur.fetchall():
        k = secao_map.get((z, sec))
        if k and k in v24_agg:
            c_name = format_cand(num, nome)
            key_cand = (num, c_name)
            if cargo == "Prefeito":
                v24_agg[k]["pref"][key_cand] = v24_agg[k]["pref"].get(key_cand, 0) + tot
            elif cargo == "Vereador":
                v24_agg[k]["ver"][key_cand] = v24_agg[k]["ver"].get(key_cand, 0) + tot

    for k, d in v24_agg.items():
        pref_sorted = [[num, nome, tot] for (num, nome), tot in sorted(d["pref"].items(), key=lambda x: -x[1])]
        ver_sorted = [[num, nome, tot] for (num, nome), tot in sorted(d["ver"].items(), key=lambda x: -x[1])]
        colegios[k]["v24"]["pref"] = pref_sorted
        colegios[k]["v24"]["ver"] = ver_sorted
        colegios[k]["top_pref_24"] = pref_sorted[0] if pref_sorted else None
        colegios[k]["top_ver_24"] = ver_sorted[0] if ver_sorted else None

    # 3. Votos 2026 por Colégio (agrupando por seção mapeada)
    v26_agg = {k: {"p2": {}, "p1": {}, "gov": {}, "sen": {}, "df": {}, "de": {}} for k in colegios}
    cur.execute("""
        SELECT nr_zona, nr_secao, ds_cargo, nr_turno, nr_votavel, nm_votavel, SUM(qt_votos) as total
        FROM votacao_secao_2026
        WHERE nr_votavel NOT IN (95, 96, 99)
        GROUP BY nr_zona, nr_secao, ds_cargo, nr_turno, nr_votavel, nm_votavel
    """)
    for z, sec, cargo, turno, num, nome, tot in cur.fetchall():
        k = secao_map.get((z, sec))
        if k and k in v26_agg:
            c_name = format_cand(num, nome)
            key_cand = (num, c_name)
            if cargo == "Presidente" and turno == 2:
                v26_agg[k]["p2"][key_cand] = v26_agg[k]["p2"].get(key_cand, 0) + tot
            elif cargo == "Presidente" and turno == 1:
                v26_agg[k]["p1"][key_cand] = v26_agg[k]["p1"].get(key_cand, 0) + tot
            elif cargo == "Governador":
                v26_agg[k]["gov"][key_cand] = v26_agg[k]["gov"].get(key_cand, 0) + tot
            elif cargo == "Senador":
                v26_agg[k]["sen"][key_cand] = v26_agg[k]["sen"].get(key_cand, 0) + tot
            elif cargo == "Deputado Federal":
                v26_agg[k]["df"][key_cand] = v26_agg[k]["df"].get(key_cand, 0) + tot
            elif cargo == "Deputado Estadual":
                v26_agg[k]["de"][key_cand] = v26_agg[k]["de"].get(key_cand, 0) + tot

    for k, d in v26_agg.items():
        p2_sorted = [[num, nome, tot] for (num, nome), tot in sorted(d["p2"].items(), key=lambda x: -x[1])]
        p1_sorted = [[num, nome, tot] for (num, nome), tot in sorted(d["p1"].items(), key=lambda x: -x[1])]
        gov_sorted = [[num, nome, tot] for (num, nome), tot in sorted(d["gov"].items(), key=lambda x: -x[1])]
        sen_sorted = [[num, nome, tot] for (num, nome), tot in sorted(d["sen"].items(), key=lambda x: -x[1])]
        df_sorted = [[num, nome, tot] for (num, nome), tot in sorted(d["df"].items(), key=lambda x: -x[1])]
        de_sorted = [[num, nome, tot] for (num, nome), tot in sorted(d["de"].items(), key=lambda x: -x[1])]

        colegios[k]["v26"]["p2"] = p2_sorted
        colegios[k]["v26"]["p1"] = p1_sorted
        colegios[k]["v26"]["gov"] = gov_sorted
        colegios[k]["v26"]["sen"] = sen_sorted
        colegios[k]["v26"]["df"] = df_sorted
        colegios[k]["v26"]["de"] = de_sorted
        colegios[k]["top_pres_26"] = p2_sorted[0] if p2_sorted else (p1_sorted[0] if p1_sorted else None)
        colegios[k]["top_de_26"] = de_sorted[0] if de_sorted else None

'''

new_text = text[:idx_start] + replacement + text[idx_end:]
with open('scripts/build_dashboard.py', 'w', encoding='utf-8') as f:
    f.write(new_text)

print('Successfully patched build_dashboard.py with section-level aggregation!')
