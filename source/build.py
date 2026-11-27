"""Builds the static Filipino Dishes site and API from the recipe files.

Run:  python source/build.py
Out:  docs/  (GitHub Pages serves this folder)
"""
import csv, glob, html, json, os, re, shutil
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'docs')  # GitHub Pages can serve the /docs folder
NUTRIENTS = ['kcal', 'protein', 'carbs', 'fat', 'fiber', 'sugar', 'sodium']

# Per-serving rules for the health tags (same keys NutriCalmay uses).
HEALTH_RULES = {
    'sodium':  ('Low Sodium',   lambda n: n['sodium'] <= 400),
    'sugar':   ('Low Sugar',    lambda n: n['sugar'] <= 5),
    'protein': ('High Protein', lambda n: n['protein'] >= 20),
    'fiber':   ('High Fiber',   lambda n: n['fiber'] >= 5),
    'fat':     ('Low Fat',      lambda n: n['fat'] <= 10),
    'calorie': ('Low Calorie',  lambda n: n['kcal'] <= 300),
}


def load_ingredients():
    rows = csv.DictReader(l for l in open(os.path.join(HERE, 'ingredients.csv'), encoding='utf-8') if not l.startswith('#'))
    out = {}
    for r in rows:
        out[r['key']] = {
            'english': r['english'],
            **{k: float(r[k] or 0) for k in NUTRIENTS},
            'allergens': (r['allergens'] or '').split(),
            'meat': (r['meat'] or '').strip(),
        }
    return out


def load_dishes():
    dishes = []
    for path in sorted(glob.glob(os.path.join(HERE, 'recipes', '*.txt'))):
        dish = None
        for line in open(path, encoding='utf-8'):
            line = line.rstrip('\n')
            if line.startswith('@ '):
                slug, name, english, category, servings, source = [p.strip() for p in line[2:].split('|')]
                dish = {'slug': slug, 'name': name, 'english': english, 'category': category,
                        'servings': int(servings), 'source': source, 'description': '',
                        'ingredients': [], 'steps': []}
                dishes.append(dish)
            elif line.startswith('d: '):
                dish['description'] = line[3:].strip()
            elif line.startswith('- '):
                m = re.match(r'- (\S+) ([\d.]+) \| (.+)', line)
                dish['ingredients'].append({'key': m.group(1), 'grams': float(m.group(2)), 'text': m.group(3).strip()})
            elif line.startswith('> '):
                dish['steps'].append(line[2:].strip())
    return dishes


def finish(dish, ingredients):
    total = dict.fromkeys(NUTRIENTS, 0.0)
    allergens, meats = set(), set()
    for item in dish['ingredients']:
        info = ingredients[item['key']]
        for k in NUTRIENTS:
            total[k] += info[k] * item['grams'] / 100
        allergens.update(info['allergens'])
        if info['meat']:
            meats.add(info['meat'])
    per = {k: round(total[k] / dish['servings'], 0 if k in ('kcal', 'sodium') else 1) for k in NUTRIENTS}
    per['kcal'], per['sodium'] = int(per['kcal']), int(per['sodium'])
    dish['nutrition'] = per
    dish['health_tags'] = [k for k, (_, ok) in HEALTH_RULES.items() if ok(per)]
    dish['allergens'] = sorted(allergens)
    dish['meats'] = sorted(meats)
    dish['ingredients'] = [{'text': i['text'], 'grams': i['grams'], 'item': ingredients[i['key']]['english']}
                           for i in dish['ingredients']]
    return dish


SUMMARY_KEYS = ['slug', 'name', 'english', 'category', 'servings', 'description',
                'nutrition', 'health_tags', 'allergens', 'meats', 'source']


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))


def main():
    ingredients = load_ingredients()
    dishes = [finish(d, ingredients) for d in load_dishes()]
    dishes.sort(key=lambda d: d['name'].lower())

    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(os.path.join(HERE, 'web'), OUT)

    meta = {
        'count': len(dishes),
        'updated': date.today().isoformat(),
        'nutrition_note': 'Per serving. Estimates computed from ingredient weights (USDA FoodData Central and '
                          'Philippine Food Composition Tables values). Not lab tested.',
        'health_tags': {k: label for k, (label, _) in HEALTH_RULES.items()},
        'categories': sorted({d['category'] for d in dishes}),
    }
    write_json(os.path.join(OUT, 'api', 'dishes.json'), {**meta, 'dishes': [{k: d[k] for k in SUMMARY_KEYS} for d in dishes]})
    for d in dishes:
        write_json(os.path.join(OUT, 'api', 'dishes', d['slug'] + '.json'), d)

    # Plain list of links so search engines and no-JS readers can still see every dish.
    links = '\n'.join(f'<li><a href="dish.html?d={d["slug"]}">{html.escape(d["name"])}</a></li>' for d in dishes)
    index = os.path.join(OUT, 'index.html')
    with open(index, encoding='utf-8') as f:
        page = f.read().replace('<!--NOSCRIPT_LIST-->', links).replace('{{COUNT}}', str(len(dishes)))
    with open(index, 'w', encoding='utf-8') as f:
        f.write(page)
    print(f'built {len(dishes)} dishes into {OUT}')


if __name__ == '__main__':
    main()
