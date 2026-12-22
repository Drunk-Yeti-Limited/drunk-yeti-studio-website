"""Conservative storefront snapshots: absence in a fetch is not a delisting."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def reviewed_retirements(source, root=ROOT):
    data = json.loads((root/'catalog-retirements.json').read_text())
    rows = data.get(source, [])
    result = {}
    for row in rows:
        key, reason = row['id'], row['reason']
        if not isinstance(key, str) or not key.strip() or not isinstance(reason, str) or not reason.strip() or key in result:
            raise ValueError(f'Invalid reviewed retirement: {source}')
        result[key] = reason
    return result

def retain_missing(current, previous, key, retired):
    """Fresh records take precedence; retain previously known missing identities."""
    def unique(rows):
        ids = [key(row) for row in rows]
        if len(set(ids)) != len(ids):
            raise ValueError('Unexpected duplicate storefront identities')
        return {key(row): row for row in rows}
    fresh, old = unique(current), unique(previous)
    retained = [row for identity, row in old.items() if identity not in fresh and identity not in retired]
    combined = [row for identity, row in fresh.items() if identity not in retired] + retained
    if set(old) - set(retired) - {key(row) for row in combined}:
        raise ValueError('Unexpected storefront record loss')
    return combined, [key(row) for row in retained]
