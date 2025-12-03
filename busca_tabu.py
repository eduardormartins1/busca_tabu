import random
from typing import List, Tuple, Dict


# ----------------------------------------------------------
# Exemplo de instância do Job Shop Scheduling
# Cada job é uma sequência de operações obrigatórias.
# Formato: (máquina, duração)
# ----------------------------------------------------------
jobs = [
    [(0, 3), (1, 2), (2, 2)],   # Job 0
    [(0, 2), (2, 1), (1, 4)],   # Job 1
    [(1, 4), (2, 3)],           # Job 2
    [(0, 4), (2, 3)],           # Job 3
    [(1, 3), (2, 5)]            # Job 4
]

# ----------------------------------------------------------
# Converte para lista linear de operações
# ----------------------------------------------------------
def flatten_jobs(jobs):
    ops = []
    for j, job in enumerate(jobs):
        for o, (mach, dur) in enumerate(job):
            ops.append((j, o, mach, dur))
    return ops


OPS = flatten_jobs(jobs)


# ----------------------------------------------------------
# Decodificador: dado uma permutação de operações,
# monta o cronograma e retorna o makespan.
# ----------------------------------------------------------
def calcular_makespan(solucao):
    # Guarda o tempo em que cada job e cada máquina ficam livres
    tempo_job = {j: 0 for j in range(len(jobs))}
    tempo_maquina = {m: 0 for m in range(3)}  # nº de máquinas fixo aqui

    for (j, o, m, dur) in solucao:
        inicio = max(tempo_job[j], tempo_maquina[m])
        fim = inicio + dur

        tempo_job[j] = fim
        tempo_maquina[m] = fim

    return max(tempo_job.values())


# ----------------------------------------------------------
# Gera vizinhos trocando duas operações da sequência
# ----------------------------------------------------------
def gerar_vizinhos(sol):
    vizinhos = []
    n = len(sol)
    for i in range(n):
        for j in range(i + 1, n):
            novo = sol.copy()
            novo[i], novo[j] = novo[j], novo[i]
            vizinhos.append((novo, (i, j)))
    return vizinhos


# ----------------------------------------------------------
# Busca Tabu
# ----------------------------------------------------------
def tabu_search(
    sol_inicial,
    iter_max=100,
    tabu_tam=30
):
    sol_atual = sol_inicial
    melhor = sol_inicial
    melhor_custo = calcular_makespan(sol_inicial)

    tabu_list = []

    for it in range(iter_max):
        vizinhos = gerar_vizinhos(sol_atual)

        melhor_viz, melhor_mov = None, None
        melhor_custo_viz = float('inf')

        for viz, mov in vizinhos:
            c = calcular_makespan(viz)

            # Movimento tabu, exceto se melhorar o melhor global
            if mov in tabu_list and c >= melhor_custo:
                continue

            if c < melhor_custo_viz:
                melhor_viz = viz
                melhor_custo_viz = c
                melhor_mov = mov

        # após o loop que seleciona melhor_viz/melhor_mov/melhor_custo_viz
        if melhor_viz is None:
            # Nenhum vizinho válido: manter a solução atual
            melhor_viz = sol_atual
            melhor_mov = None
            melhor_custo_viz = calcular_makespan(sol_atual)

        # Atualiza solução atual
        sol_atual = melhor_viz

        # Atualiza lista tabu apenas se houver movimento válido
        if melhor_mov is not None:
            tabu_list.append(melhor_mov)
            if len(tabu_list) > tabu_tam:
                tabu_list.pop(0)

        # Atualiza melhor solução global
        if melhor_custo_viz < melhor_custo:
            melhor = melhor_viz
            melhor_custo = melhor_custo_viz

        # print opcional
        # print(f"Iter {it:3d} | Makespan: {melhor_custo_viz}")

    return melhor, melhor_custo


# ----------------------------------------------------------
# Execução
# ----------------------------------------------------------
if __name__ == "__main__":
    sol0 = OPS.copy()
    random.shuffle(sol0)

    print("Solucao inicial embaralhada:")
    print(sol0)

    melhor, custo = tabu_search(sol0, iter_max=100, tabu_tam=30)

    print("\nMelhor sequencia encontrada:")
    print(melhor)
    print("Makespan:", custo)
