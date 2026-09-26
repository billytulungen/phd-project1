"""Tingkat konflik stasioner yang tersirat oleh probabilitas transisi di log 110.

Membaca P(y_t=1 | y_{t-1}, y_{t-2}) per luaran dan kelompok (n = never-exposed,
e = terpapar sebelum paparan) dari 2. log/110_markov_simulation_nb2005.log dan
mencetak P(y=1) pada distribusi stasioner rantai Markov orde dua.
"""
import re, pathlib
import numpy as np

LOG = pathlib.Path("/Users/billytulungen/PhD Project/2. paper 1/2. log/110_markov_simulation_nb2005.log")
t = LOG.read_text(errors="ignore")
S = [(0, 0), (0, 1), (1, 0), (1, 1)]
for y in ["conflict_gate", "conflict_any"]:
    for g in ["n", "e"]:
        p = {}
        for a, b in S:
            m = re.search(rf"RESULT trans {y} {g} l1={a} l2={b}: ([\d.]+)", t)
            p[(a, b)] = float(m.group(1))
        T = np.zeros((4, 4))
        for i, (a, b) in enumerate(S):
            T[i, S.index((1, a))] += p[(a, b)]
            T[i, S.index((0, a))] += 1 - p[(a, b)]
        w, v = np.linalg.eig(T.T)
        s = np.real(v[:, np.argmin(abs(w - 1))])
        s /= s.sum()
        print(f"RESULT stationary {y} {g}: {sum(s[i] * p[S[i]] for i in range(4)):.4f}")
