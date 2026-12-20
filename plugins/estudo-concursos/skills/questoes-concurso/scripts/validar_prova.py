#!/usr/bin/env python3
"""Valida o prova.json antes de gerar HTML/PDF.

Uso: python3 validar_prova.py prova.json
Sai com código 1 se houver erros; avisos não bloqueiam.
"""
import json
import sys
from collections import Counter


def validar(prova):
    erros, avisos = [], []
    tipo = prova.get("tipo")
    if tipo not in ("multipla_escolha", "certo_errado"):
        erros.append(f"'tipo' deve ser 'multipla_escolha' ou 'certo_errado' (veio {tipo!r}).")
    for campo in ("titulo", "banca"):
        if not str(prova.get(campo, "")).strip():
            erros.append(f"Campo obrigatório vazio: '{campo}'.")
    pont = prova.get("pontuacao") or {}
    for k in ("acerto", "erro", "branco"):
        if not isinstance(pont.get(k), (int, float)):
            erros.append(f"'pontuacao.{k}' deve ser número.")
    qs = prova.get("questoes")
    if not isinstance(qs, list) or not qs:
        erros.append("'questoes' deve ser uma lista não vazia.")
        return erros, avisos

    numeros = [q.get("numero") for q in qs]
    if len(set(numeros)) != len(numeros):
        erros.append("Há números de questão repetidos.")
    gabs, assuntos, n_alts = Counter(), Counter(), Counter()

    for i, q in enumerate(qs, 1):
        tag = f"Questão {q.get('numero', i)}"
        if not str(q.get("enunciado", "")).strip():
            erros.append(f"{tag}: enunciado vazio.")
        if not str(q.get("comentario", "")).strip():
            erros.append(f"{tag}: falta a resolução comentada ('comentario').")
        if not str(q.get("assunto", "")).strip():
            avisos.append(f"{tag}: sem 'assunto' (as estatísticas por assunto ficam incompletas).")
        assuntos[q.get("assunto") or "(sem assunto)"] += 1
        g = str(q.get("gabarito", "")).strip().upper()
        gabs[g] += 1

        if tipo == "certo_errado":
            if g not in ("C", "E"):
                erros.append(f"{tag}: gabarito deve ser 'C' ou 'E' (veio {g!r}).")
            if q.get("alternativas"):
                avisos.append(f"{tag}: prova Certo/Errado não usa 'alternativas' (serão ignoradas).")
        elif tipo == "multipla_escolha":
            alts = q.get("alternativas") or []
            letras = [str(a.get("letra", "")).strip().upper() for a in alts]
            n_alts[len(alts)] += 1
            if len(alts) < 2:
                erros.append(f"{tag}: precisa de ao menos 2 alternativas.")
            esperado = [chr(65 + k) for k in range(len(alts))]
            if letras != esperado:
                erros.append(f"{tag}: letras devem ser {''.join(esperado)} em ordem (veio {''.join(letras)}).")
            if g not in letras:
                erros.append(f"{tag}: gabarito {g!r} não está entre as alternativas.")
            textos = [str(a.get("texto", "")).strip().lower() for a in alts]
            if any(not t for t in textos):
                erros.append(f"{tag}: alternativa com texto vazio.")
            if len(set(textos)) != len(textos):
                erros.append(f"{tag}: alternativas repetidas.")
            if alts and g in letras:
                tam = [len(t) for t in textos]
                idx = letras.index(g)
                if len(alts) >= 4 and tam[idx] == max(tam) and tam[idx] > 1.6 * sorted(tam)[-2]:
                    avisos.append(f"{tag}: a correta é bem mais longa que as outras (pista involuntária).")
            ca = q.get("comentarios_alternativas")
            if ca:
                faltam = [l for l in letras if l not in {k.upper() for k in ca}]
                if faltam:
                    avisos.append(f"{tag}: 'comentarios_alternativas' sem as letras {faltam}.")

    if tipo == "multipla_escolha" and len(n_alts) > 1:
        avisos.append(f"Número de alternativas varia entre questões: {dict(n_alts)}.")

    total = len(qs)
    if tipo == "multipla_escolha" and total >= 10 and n_alts:
        k = max(n_alts, key=n_alts.get)
        ideal = total / k
        for letra in (chr(65 + j) for j in range(k)):
            if gabs[letra] > ideal * 1.8 + 1 or (gabs[letra] == 0 and total >= 2 * k):
                avisos.append(f"Distribuição do gabarito desequilibrada: {dict(sorted(gabs.items()))}.")
                break
        seq = [str(q.get("gabarito", "")).upper() for q in qs]
        for j in range(len(seq) - 3):
            if len(set(seq[j:j + 4])) == 1:
                avisos.append(f"Mesma letra 4 vezes seguidas a partir da questão {qs[j].get('numero')}.")
                break
    if tipo == "certo_errado" and total >= 6:
        pc = gabs["C"] / total
        if pc < 0.35 or pc > 0.65:
            avisos.append(f"Proporção de itens Certos fora de 35–65%: {pc:.0%}.")
    return erros, avisos, gabs, assuntos


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    with open(sys.argv[1], encoding="utf-8") as f:
        try:
            prova = json.load(f)
        except json.JSONDecodeError as e:
            print(f"ERRO: JSON inválido — {e}")
            sys.exit(1)
    r = validar(prova)
    erros, avisos = r[0], r[1]
    print(f"Prova: {prova.get('titulo')} | Banca: {prova.get('banca')} | Tipo: {prova.get('tipo')}")
    print(f"Questões: {len(prova.get('questoes') or [])}")
    if len(r) > 2:
        gabs, assuntos = r[2], r[3]
        print("Gabarito:", ", ".join(f"{k}={v}" for k, v in sorted(gabs.items())))
        print("Assuntos:", "; ".join(f"{k} ({v})" for k, v in assuntos.most_common()))
    for a in avisos:
        print("AVISO:", a)
    for e in erros:
        print("ERRO:", e)
    if erros:
        sys.exit(1)
    print("OK — pode gerar HTML/PDF.")


if __name__ == "__main__":
    main()
