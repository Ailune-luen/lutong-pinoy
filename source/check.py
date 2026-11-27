"""Quick check of the recipe files: unknown ingredient keys, missing parts, duplicate slugs."""
import csv, glob, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
keys = {r['key'] for r in csv.DictReader(l for l in open(os.path.join(HERE, 'ingredients.csv'), encoding='utf-8') if not l.startswith('#'))}
seen, total, problems = {}, 0, []
for path in sorted(glob.glob(os.path.join(HERE, 'recipes', '*.txt'))):
    dish = None
    for n, line in enumerate(open(path, encoding='utf-8'), 1):
        line = line.rstrip('\n')
        where = f'{os.path.basename(path)}:{n}'
        if line.startswith('@ '):
            parts = [p.strip() for p in line[2:].split('|')]
            if len(parts) != 6: problems.append(f'{where} header needs 6 parts')
            dish = parts[0]; total += 1
            if dish in seen: problems.append(f'{where} duplicate slug {dish} (also {seen[dish]})')
            seen[dish] = where
        elif line.startswith('- '):
            m = re.match(r'- (\S+) ([\d.]+) \| .+', line)
            if not m: problems.append(f'{where} bad ingredient line'); continue
            if m.group(1) not in keys: problems.append(f'{where} unknown key {m.group(1)}')
print(f'{total} dishes')
print('\n'.join(problems) or 'no problems')
