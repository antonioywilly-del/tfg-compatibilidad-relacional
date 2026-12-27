"""Auditoría agregada de identidad; entrada explícita JSONL o demo ficticia.

No modifica archivos, no imprime identificadores y no crea particiones.
"""
import argparse
from collections import Counter
import json
from pathlib import Path


def audit(records, requested_folds=None):
    parent = {}
    issues = Counter()
    edges = []
    relationships = set()
    pairs = set()

    if not records:
        issues['empty_dataset'] += 1

    def find(node):
        parent.setdefault(node, node)
        if parent[node] != node:
            parent[node] = find(parent[node])
        return parent[node]

    for row in records:
        relation = row.get('relationship_id')
        if not isinstance(relation, str) or not relation.strip():
            issues['missing_relationship_id'] += 1
        elif relation in relationships:
            issues['duplicate_relationship_id'] += 1
        else:
            relationships.add(relation)
        a, b = row.get('person_a_id'), row.get('person_b_id')
        if not all(isinstance(value, str) and value.strip() for value in (a, b)):
            issues['missing_person_id'] += 1
            continue
        if a != a.strip() or b != b.strip():
            issues['person_id_outer_whitespace'] += 1
        if a == b:
            issues['same_person_both_sides'] += 1
            continue
        pair = tuple(sorted((a, b)))
        if pair in pairs:
            issues['duplicate_person_pair'] += 1
        pairs.add(pair)
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra
        edges.append((a, b))
    sizes = Counter(find(a) for a, _ in edges)
    people = Counter(find(node) for node in list(parent))
    components = sorted(({'relationships': count, 'persons': people[group]}
                         for group, count in sizes.items()),
                        key=lambda item: (-item['relationships'], -item['persons']))
    largest = max(sizes.values(), default=0)
    return {
        'records': len(records),
        'valid_identity_edges': len(edges),
        'unique_persons': len(parent),
        'components': len(components),
        'component_sizes': components,
        'largest_component_relationship_fraction': largest / len(edges) if edges else None,
        'issues': dict(sorted(issues.items())),
        'identity_review_required': bool(issues),
        'requested_folds': requested_folds,
        'component_count_supports_requested_folds':
            len(components) >= requested_folds if requested_folds is not None else None,
        'count_is_sufficient_for_full_evaluation': False,
        'note': 'El conteo es necesario, no garantiza equilibrio, incertidumbre o inner CV. No se han creado splits.',
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--input', type=Path, help='Archivo JSONL autorizado, leído sin cambios')
    source.add_argument('--demo', action='store_true', help='Solo ejemplos ficticios en memoria')
    parser.add_argument('--folds', type=int, default=None)
    args = parser.parse_args()
    if args.folds is not None and args.folds < 2:
        parser.error('--folds debe ser al menos 2')
    if args.demo:
        records = [
            {'relationship_id': 'demo_r1', 'person_a_id': 'demo_p1', 'person_b_id': 'demo_p2'},
            {'relationship_id': 'demo_r2', 'person_a_id': 'demo_p2', 'person_b_id': 'demo_p3'},
            {'relationship_id': 'demo_r3', 'person_a_id': 'demo_p4', 'person_b_id': 'demo_p5'},
        ]
    else:
        try:
            with args.input.open(encoding='utf-8') as stream:
                records = [json.loads(line) for line in stream if line.strip()]
        except (OSError, ValueError):
            parser.exit(2, 'No se pudo leer un JSONL válido. No se muestran rutas o contenidos de los registros.\n')
        if any(not isinstance(row, dict) for row in records):
            parser.exit(2, 'Cada registro JSONL debe ser un objeto.\n')
    result = audit(records, args.folds)
    result['is_demo'] = args.demo
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
