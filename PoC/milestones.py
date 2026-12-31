"""Check hard prerequisite milestones; impact and feedback links are not prerequisites."""


def has_hard_cycle(edges):
    graph = {}
    for prerequisite, dependent, kind in edges:
        if kind not in {'hard', 'feedback', 'impact', 'provenance', 'delivery'}:
            raise ValueError('unknown edge kind')
        if not prerequisite or not dependent:
            raise ValueError('missing milestone')
        if kind == 'hard':
            graph.setdefault(prerequisite, []).append(dependent)
            graph.setdefault(dependent, [])
    active = set()
    done = set()

    def visit(node):
        if node in active:
            return True
        if node in done:
            return False
        active.add(node)
        if any(visit(next_node) for next_node in graph[node]):
            return True
        active.remove(node)
        done.add(node)
        return False

    return any(visit(node) for node in graph if node not in done)
