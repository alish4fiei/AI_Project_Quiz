"""Implement the TODO functions for Project 2 using the Python standard library.

Keep the public function names and signatures. See support/API.md for the
complete contract. Leave the instance and other input data unchanged.
"""
from __future__ import annotations

import copy

_CSP_METHODS = {
    'bt': (False, False),
    'bt_mrv': (True, False),
    'bt_fc': (False, True),
    'bt_mrv_fc': (True, True),
    'bt_mrv_fc_ac3': (True, True),
}

def build_domains(instance):
    """Return each exam's domain in the required format and order."""
    closed = {}
    for closure in instance['closures']:
        closed.setdefault(closure['room_id'], set()).update(closure['slots'])
    instructor_slots = {p['id']: set(p['available_slots']) for p in instance['instructors']}

    domains = {}
    for exam in instance['exams']:
        exam_slots = set(exam['allowed_slots']) & instructor_slots[exam['instructor']]
        rooms = [
            room for room in instance['rooms']
            if room['capacity'] >= exam['students']
               and set(exam['required_features']) <= set(room['features'])
        ]
        values = []
        for start in range(1, instance['num_slots'] - exam['duration'] + 2):
            needed = set(range(start, start + exam['duration']))
            if not needed <= exam_slots:
                continue
            for room in rooms:
                free = set(room['available_slots']) - closed.get(room['id'], set())
                if needed <= free:
                    values.append([start, room['id']])
        domains[exam['id']] = values
    return domains


def pair_conflicts(instance, a, va, b, vb):
    """Return every violated pair rule in the order defined by the contract."""
    """Return every violated pair rule in the order defined by the contract."""
    exams = {exam['id']: exam for exam in instance['exams']}
    start_a, room_a = va
    start_b, room_b = vb
    end_a = start_a + exams[a]['duration']  # half-open interval [start, end)
    end_b = start_b + exams[b]['duration']

    violations = []
    if max(start_a, start_b) < min(end_a, end_b):
        if room_a == room_b:
            violations.append('room')
        if exams[a]['instructor'] == exams[b]['instructor']:
            violations.append('instructor')
        if set(exams[a]['groups']) & set(exams[b]['groups']):
            violations.append('students')

    for rule in instance['min_gaps']:
        if {rule['a'], rule['b']} == {a, b}:
            free = rule['free_slots']
            if not (end_a + free <= start_b or end_b + free <= start_a):
                violations.append('gap')

    starts = {a: start_a, b: start_b}
    ends = {a: end_a, b: end_b}
    for rule in instance['precedence']:
        before, after = rule['before'], rule['after']
        if {before, after} == {a, b} and ends[before] + rule['free_slots'] > starts[after]:
            violations.append(f'precedence:{before}>{after}')
    return violations


def _is_valid_value(value, domain):
    """True if value is [int, str] and belongs to the domain (1.0 and True are rejected)."""
    return (isinstance(value, list) and len(value) == 2
            and type(value[0]) is int and isinstance(value[1], str)
            and value in domain)

def evaluate(instance, assignment):
    """Return hard_violations, changed_exams, and cost for a complete assignment."""
    domains = build_domains(instance)
    ids = [exam['id'] for exam in instance['exams']]
    if not isinstance(assignment, dict) or set(assignment) != set(ids):
        raise ValueError('assignment must contain every exam exactly once')
    for exam in ids:
        if not _is_valid_value(assignment[exam], domains[exam]):
            raise ValueError(f'invalid value for exam {exam}: {assignment[exam]!r}')

    hard = 0
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:  # each unordered pair once
            hard += len(pair_conflicts(instance, a, assignment[a], b, assignment[b]))
    original = instance['original_schedule']
    changed = sum(assignment[exam] != list(original[exam]) for exam in ids)
    return {'hard_violations': hard, 'changed_exams': changed,
            'cost': (len(ids) + 1) * hard + changed}


def evaluate_move(instance, state, exam, new_value, current_metrics):
    """Update all metrics by checking only the pairs that include exam.

    current_metrics must describe state before the move. See support/API.md.
    """
    # TODO: Implement this function.
    raise NotImplementedError('تابع evaluate_move را در submission.py تکمیل کنید.')

def _is_consistent(instance, assignment, exam, value, stats=None):
    """True if exam=value breaks no rule with any other assigned exam."""
    for other, other_value in assignment.items():
        if other == exam:
            continue
        if stats is not None:
            stats['constraint_checks'] += 1
        if pair_conflicts(instance, exam, value, other, other_value):
            return False
    return True

def _select_mrv(instance, assignment, domains, stats=None):
    best_exam, best_count = None, None
    for item in instance['exams']:
        exam = item['id']
        if exam in assignment:
            continue
        count = sum(_is_consistent(instance, assignment, exam, value, stats)
                    for value in domains[exam])
        if best_count is None or count < best_count:  # ties keep input order
            best_exam, best_count = exam, count
    return best_exam


def select_mrv(instance, assignment, domains):
    """Return the next exam ID, or None when all exams are assigned."""
    return _select_mrv(instance, assignment, domains)


def _forward_check(instance, assignment, domains, assigned_exam, stats=None):
    chosen = assignment[assigned_exam]
    pruned = copy.deepcopy(domains)
    pruned[assigned_exam] = [list(chosen)]
    for item in instance['exams']:
        exam = item['id']
        if exam in assignment:
            continue
        kept = []
        for value in pruned[exam]:
            if stats is not None:
                stats['constraint_checks'] += 1
            if not pair_conflicts(instance, exam, value, assigned_exam, chosen):
                kept.append(value)
        if stats is not None:
            stats['pruned_values'] += len(pruned[exam]) - len(kept)
        pruned[exam] = kept
        if not kept:
            return None
    return pruned

def forward_check(instance, assignment, domains, assigned_exam):
    """Return pruned domains, or None if a domain is empty."""
    return _forward_check(instance, assignment, domains, assigned_exam)

def hill_step(instance, state):
    """Return the best strictly improving neighbor, or None if there is none."""
    # TODO: Implement this function.
    raise NotImplementedError('تابع hill_step را در submission.py تکمیل کنید.')


def choose_neighbor(instance, state, rng):
    """Sample a neighbor uniformly, or return None when there are no neighbors."""
    # TODO: Implement this function.
    raise NotImplementedError('تابع choose_neighbor را در submission.py تکمیل کنید.')


def accept_move(delta, temperature, u):
    """Return a bool. Use a positive, finite temperature and u in [0, 1)."""
    # TODO: Implement this function.
    raise NotImplementedError('تابع accept_move را در submission.py تکمیل کنید.')


def _new_stats():
    return dict.fromkeys(
        ['nodes', 'backtracks', 'constraint_checks', 'pruned_values',
         'objective_evaluations', 'accepted_moves', 'accepted_worse',
         'iterations', 'ac3_pruned_values'], 0)


def _result(status, reason, stats, trace, assignment=None, metrics=None):
    return {'status': status, 'assignment': assignment, 'reason': reason,
            'metrics': metrics, 'stats': stats, 'trace': trace}
def _solve_csp(instance, method, config):
    use_mrv, use_fc = _CSP_METHODS[method]
    max_nodes = config.get('max_nodes', 100000)
    if type(max_nodes) is not int or max_nodes <= 0:
        raise ValueError('max_nodes must be a positive integer')
    tracing = bool(config.get('trace', False))

    stats = _new_stats()
    trace = []

    def record(event, **data):
        if tracing:
            trace.append({'event': event, **copy.deepcopy(data)})

    ids = [exam['id'] for exam in instance['exams']]
    domains = build_domains(instance)
    if any(not domains[exam] for exam in ids):
        return _result('UNSAT', 'empty_domain', stats, trace)

    if method == 'bt_mrv_fc_ac3':  # bonus: works once ac3() is implemented
        reduced = ac3(instance, domains)
        record('ac3', before=domains, after=reduced)
        if reduced is None:
            return _result('UNSAT', 'ac3_inconsistent', stats, trace)
        stats['ac3_pruned_values'] = sum(len(domains[x]) - len(reduced[x]) for x in ids)
        domains = reduced

    assignment = {}

    def search(domains):
        if stats['nodes'] >= max_nodes:
            raise _NodeBudgetReached
        stats['nodes'] += 1
        if len(assignment) == len(ids):
            return True

        if use_mrv:
            exam = _select_mrv(instance, assignment, domains, stats)
        else:
            exam = next(x for x in ids if x not in assignment)
        record('select', assignment=assignment, domains=domains, exam=exam)

        for value in domains[exam]:
            if not _is_consistent(instance, assignment, exam, value, stats):
                continue
            assignment[exam] = list(value)
            record('assign', exam=exam, value=value)

            if use_fc:
                child = _forward_check(instance, assignment, domains, exam, stats)
                record('forward_check', exam=exam, assignment=assignment,
                       before=domains, after=child)
            else:
                child = domains

            if child is not None and search(child):
                return True
            del assignment[exam]
            record('undo', exam=exam)

        stats['backtracks'] += 1
        return False

    try:
        found = search(domains)
    except _NodeBudgetReached:
        return _result('STOPPED', 'node_budget', stats, trace)
    if not found:
        return _result('UNSAT', 'exhausted', stats, trace)
    solution = {exam: list(assignment[exam]) for exam in ids}
    return _result('SOLVED', 'feasible', stats, trace, solution, evaluate(instance, solution))


def _solve_local(instance, method, config):
    """hill_climbing and simulated_annealing (second member's part)."""
    # TODO: Implement this function.
    raise NotImplementedError('تابع _solve_local را در submission.py تکمیل کنید.')


def solve(instance, method, config=None):
    """Run one of the methods defined in support/API.md.

    Required: bt, bt_mrv, bt_fc, bt_mrv_fc, hill_climbing, simulated_annealing.
    Bonus: bt_mrv_fc_ac3. See the API for budgets, result fields, and trace events.
    """
    config = dict(config or {})
    if method in _CSP_METHODS:
        return _solve_csp(instance, method, config)
    if method in ('hill_climbing', 'simulated_annealing'):
        return _solve_local(instance, method, config)
    raise ValueError(f'unknown method: {method}')

class _NodeBudgetReached(Exception):
    """Raised to leave the recursive search when max_nodes is used up."""

def ac3(instance, domains):
    """Bonus: Return arc-consistent domains or None if a domain becomes empty."""
    # TODO (optional): Implement AC-3.
    raise NotImplementedError('تابع ac3 را در submission.py تکمیل کنید.')


def repair_sequence(instance, closure_batches, config=None):
    """Repair the initial closure and then each additional batch in order.

    Call solve for each stage. Use the last successful timetable as the
    reference for counting changes in the next stage.
    """
    # TODO: Implement this function.
    raise NotImplementedError('تابع repair_sequence را در submission.py تکمیل کنید.')
