import json
import os

ROOT = os.path.dirname(__file__)
USERS_FILE = os.path.join(ROOT, 'users.json')
RESULTS_FILE = os.path.join(ROOT, 'results.json')


def load_json(path, default):
    if not os.path.exists(path):
        return default
    with open(path, 'r', encoding='utf-8') as f:
        try:
            return json.load(f)
        except Exception:
            return default


def save_json(path, data):
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def main():
    users = load_json(USERS_FILE, {})
    results = load_json(RESULTS_FILE, {})
    changed = False

    for email, records in results.items():
        # determine prefix
        uname = (users.get(email) or {}).get('username') or ''
        prefix = ''
        for ch in uname:
            if ch.strip():
                prefix = ch.lower()
                break
        if not prefix:
            prefix = (email[0].lower() if email else 'u')

        # find current max
        max_num = 100
        for r in records:
            pid = r.get('patient_id')
            if isinstance(pid, str) and pid.startswith(prefix):
                try:
                    n = int(pid[len(prefix):])
                    if n > max_num:
                        max_num = n
                except Exception:
                    pass

        # assign missing ids
        for r in records:
            if not r.get('patient_id'):
                max_num += 1
                r['patient_id'] = f"{prefix}{max_num}"
                changed = True

        # ensure records sorted by numeric id
        def keyfn(rr):
            pid = rr.get('patient_id') or ''
            if isinstance(pid, str) and pid.startswith(prefix):
                try:
                    return int(pid[len(prefix):])
                except Exception:
                    return 10**9
            return 10**9
        records.sort(key=keyfn)
        results[email] = records

    if changed:
        save_json(RESULTS_FILE, results)
        print('Updated results.json with patient_id values.')
    else:
        print('No changes needed; all records already have patient_id where applicable.')


if __name__ == '__main__':
    main()
