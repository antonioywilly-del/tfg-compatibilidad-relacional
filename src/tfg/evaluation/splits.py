"""Componentes conexas del grafo de identidades, antes de cualquier aumento."""
import numpy as np
from sklearn.model_selection import GroupKFold

def component_groups(frame):
    parent = {}
    def find(x):
        parent.setdefault(x,x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a,b in zip(frame.person_a_id, frame.person_b_id):
        if not isinstance(a,str) or not isinstance(b,str) or not a or not b or a==b:
            raise ValueError("Identidades ausentes/invalidas")
        ra,rb = find(a),find(b)
        parent[max(ra,rb)] = min(ra,rb)
    return np.array([find(a) for a in frame.person_a_id])

def assert_disjoint(train,test):
    a = set(train.person_a_id) | set(train.person_b_id)
    b = set(test.person_a_id) | set(test.person_b_id)
    if a & b:
        raise ValueError("Leakage de identidades entre particiones")

def person_disjoint_folds(frame, n_splits=5, seed=20260927):
    groups = component_groups(frame)
    if len(set(groups)) < n_splits:
        raise ValueError("Componentes insuficientes: no dividir una componente para forzar CV")
    cv = GroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
    for train,test in cv.split(frame,groups=groups):
        assert_disjoint(frame.iloc[train],frame.iloc[test])
        yield train,test
