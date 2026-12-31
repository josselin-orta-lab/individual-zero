"""Frozen post-hoc actual paid temporal history diagnostics, no native execution."""
import collections,hashlib,itertools,json,gzip,math,pathlib,sys

def need(ok,msg):
    if not ok: raise ValueError(msg)

def matching_pairs(history,gap,prior):
    need(type(gap) is int and gap>0 and type(prior) is bool and 1<=len(history)<=8,'invalid history context')
    need(all(type(t) is int and t>=0 and type(b) is bool for t,b in history) and len({t for t,b in history})==len(history),'invalid or duplicate stamps')
    history=sorted(history);pairs=[(a,b) for a,b in itertools.combinations(history,2) if b[0]-a[0]==gap]
    return pairs,[p for p in pairs if p[0][1] is prior]

def disjoint_support(matches):
    need(len(matches)<=7,'fixed positive gap permits at most seven distinct edges in eight stamps')
    return max((len(seq) for n in range(len(matches)+1) for seq in itertools.combinations(matches,n) if len({v[0] for a,b in seq for v in (a,b)})==2*len(seq)),default=0)

def audit(root):
    r = pathlib.Path(root)
    need(r.resolve() == r and r.is_dir() and (not r.is_symlink()), 'paid support evidence contract line 1')
    h = lambda b: hashlib.sha256(b).hexdigest()
    need(h((r / 'COLD_REPORT.json').read_bytes()) == 'ccf6896bd7798a0187fcc78535dac40a28f66fee6a45b16ff7ea9e7d39d13558', 'paid support evidence contract line 2')
    inv = json.loads((r / 'CUSTODY_INVENTORY.json').read_bytes())
    need(h((r / 'CUSTODY_INVENTORY.json').read_bytes()) == '71ab2fa7fbcfff53417839c065971d20a33984dabdb73a15731b1c7c300b5680', 'paid support evidence contract line 2')
    pins = {f['path']: f for f in inv['files']}
    plan = json.loads((r / 'PLAN.json').read_bytes())
    need(h((r / 'PLAN.json').read_bytes()) == 'e3743e9b165437f7946c71f5a1cd737ed7ba7c1eba443946624e7486c5376844', 'paid support evidence contract line 2')
    rows = []
    stamps = []
    tot = collections.Counter()
    cost = collections.Counter()
    pairkeys = set()
    allused = collections.Counter()
    for i, u in enumerate(plan['units']):
        if u['arm'] != 'temporal-truth':
            continue
        rel = f'unit-{i:02}/ORIGINAL.json.gz'
        b = (r / rel).read_bytes()
        need(h(b) == pins[rel]['sha256'], 'paid support evidence contract line 6')
        x = json.loads(gzip.decompress(b))
        ts = x['private_temporal_truth_witness']['rows']
        ss = x['private_temporal_settlement']['rows']
        need(len(ts) == len(ss) == 48 and x['experimental_policy']['name'] == u['policy'], 'paid support evidence contract line 6')

        def truth(t):
            p = ts[t - 1]['primitive']
            need(p['t'] == t, 'paid support evidence contract line 8')
            return p['origin_wet'] if p['status'] == 'OBSERVED_PREDECISION_WORLD_BIT' else None
        for s in ss:
            t = s['t']
            need(s['after_decision']['pulse'] == t - 1 and s['after_settlement']['pulse'] == t, 'paid support evidence contract line 10')
            storage = s['storage']
            tot['storage:' + storage['status']] += 1
            if storage['status'] == 'STAMP_STORED':
                actual = truth(t)
                stamps.append((storage['visible_bit'], actual))
                need(type(storage['visible_bit']) is bool, 'paid support evidence contract line 13')
                for k in ('cycles', 'memory_items'):
                    cost['stamp_' + k] += storage['work_after'][k] - storage['work_before'][k]
            q = s['query']
            tot['query:' + q['status']] += 1
            if q['status'] != 'MEASURED':
                continue
            rr = q['raw_receipt']
            hist = sorted((tuple(v) for v in s['after_decision']['slots'] if v is not None))
            gap = rr['arrival_gap']
            prior = rr['previous_bit']
            pairs, matches = matching_pairs(hist, gap, prior)
            need(len(matches) == rr['support'] and sum((b[1] for a, b in matches)) == rr['wet'], 'paid support evidence contract line 17')
            dis = disjoint_support(matches)
            for k in ('cycles', 'memory_items'):
                cost['query_' + k] += q['work_after'][k] - q['work_before'][k]
            actual = truth(t + rr['planned_moves']) if t + rr['planned_moves'] <= 48 else None
            last = truth(hist[-1][0] + 1)
            current = truth(t)
            same = tuple(((a[0], b[0]) for a, b in matches))
            key = (u['pair'], same)
            reused = key in pairkeys
            pairkeys.add(key)
            for a, b in matches:
                allused[u['pair'], a[0], b[0]] += 1
            row = {'pair': u['pair'], 't': t, 'cell': [u[k] for k in ('block', 'root', 'alternative', 'stock_pattern')], 'slots': len(hist), 'gap': gap, 'elapsed': rr['elapsed_gap'], 'support': rr['support'], 'gap_only_support': len(pairs), 'disjoint_support': dis, 'reused_match_set': reused, 'previous_bit': prior, 'previous_world_truth': last, 'current_bit': current, 'future_bit': actual, 'baseline': q['baseline_p'], 'q': rr['probability'], 'shrunk': (rr['wet'] + 2 * q['baseline_p']) / (rr['support'] + 2) if rr['support'] >= 2 else None, 'history_wet_fraction': sum((v[1] for v in hist)) / len(hist), 'matched_pairs': [list(v) for v in same]}
            rows.append(row)
    need(len(rows) == 149, 'paid support evidence contract line 25')
    labels = [x for x in rows if x['support'] >= 2]
    need(len(labels) == 52 and all((type(x['future_bit']) is bool for x in labels)), 'paid support evidence contract line 25')

    def hist(v):
        return dict(sorted(collections.Counter(v).items(), key=lambda x: str(x[0])))

    def mse(rs, k):
        return math.fsum(((float(x[k]) - int(x['future_bit'])) ** 2 for x in rs)) / len(rs) if rs else None
    summary = {'status': 'READONLY_POSTHOC_ACTUAL_PAID_HISTORY_DIAGNOSTIC_NO_POLICY_GAIN', 'original_inventory_sha256': h((r / 'CUSTODY_INVENTORY.json').read_bytes()), 'measured': len(rows), 'supported': len(labels), 'totals': dict(tot), 'paid_work': dict(cost), 'stamp_truth': hist((f'{x}:{y}' for x, y in stamps)), 'support_hist': hist((x['support'] for x in rows)), 'gap_only_support_hist': hist((x['gap_only_support'] for x in rows)), 'slots_hist': hist((x['slots'] for x in rows)), 'gap_hist': hist((x['gap'] for x in rows)), 'insufficient_partition': {'gap_only_insufficient': sum((x['gap_only_support'] < 2 for x in rows if x['support'] < 2)), 'bit_condition_loses_support': sum((x['gap_only_support'] >= 2 for x in rows if x['support'] < 2))}, 'supported_disjoint_hist': hist((x['disjoint_support'] for x in labels)), 'supported_reused_match_set': sum((x['reused_match_set'] for x in labels)), 'distinct_historical_pairs': len(allused), 'historical_pair_reuse_hist': hist(allused.values()), 'supported_previous_vs_actual_stamp': hist((f"{x['previous_bit']}:{x['previous_world_truth']}" for x in labels)), 'supported_previous_vs_future': hist((f"{x['previous_bit']}:{x['future_bit']}" for x in labels)), 'mse_on_supported': {k: mse(labels, k) for k in ('baseline', 'q', 'shrunk', 'previous_bit', 'history_wet_fraction')}, 'mse_by_support': {str(n): {'rows': len(rs), **{k: mse(rs, k) for k in ('baseline', 'q', 'shrunk')}} for n in sorted({x['support'] for x in labels}) for rs in [[x for x in labels if x['support'] == n]]}, 'extreme_q': {'count': sum((x['q'] in (0, 1) for x in labels)), 'incorrect': sum((x['q'] in (0, 1) and x['q'] != int(x['future_bit']) for x in labels))}, 'scope': 'Actual paid observations only; post-hoc alternative scores exploratory on same support rows, no causal or adaptive inference, no pair independence asserted.'}
    need(abs(summary['mse_on_supported']['q'] - 0.5215010683760684) < 1e-14 and abs(summary['mse_on_supported']['baseline'] - 0.38354719095265455) < 1e-14, 'paid support evidence contract line 29')
    return {'summary':summary,'rows':rows}

def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'

if __name__=='__main__':
    root,out=sys.argv[1:];report=audit(root)
    with pathlib.Path(out).open('xb') as f:f.write(canon(report))
    print(hashlib.sha256(canon(report)).hexdigest())
