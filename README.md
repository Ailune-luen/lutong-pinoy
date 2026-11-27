# Lutong Pinoy

307 Filipino dishes with ingredients, simple Tagalog steps and estimated nutrition.
It is a free JSON API on GitHub Pages. No key needed.

## Files

- `source/recipes/*.txt` – the dishes (one block per dish)
- `source/ingredients.csv` – nutrition per 100 g for each ingredient
- `source/check.py` – checks the dish files for mistakes
- `source/build.py` – makes the website in `docs/`
- `source/web/` – the page templates
- `docs/` – the finished website (this is what GitHub Pages shows)

## Put it online (GitHub Pages)

1. Make a new **public** repo on GitHub, for example `lutong-pinoy`.
2. Upload everything in this folder to the repo.
3. Go to **Settings → Pages**.
4. Under "Build and deployment", pick **Deploy from a branch**.
5. Pick branch **main** and folder **/docs**. Click **Save**.
6. Wait 1–2 minutes. The site is at `https://USERNAME.github.io/lutong-pinoy/`.
7. The API is at `https://USERNAME.github.io/lutong-pinoy/api/dishes.json`.

## Add or change a dish

1. Edit a file in `source/recipes/`.
2. Run `python source/check.py`. It must say "no problems".
3. Run `python source/build.py`.
4. Upload the changed files.

## Dish format

```
@ slug | Pangalan | English name | Kategorya | servings | Source URL
d: maikling paglalarawan
- ingredient_key grams | text na makikita ng tao
> hakbang
```

## API

- `api/dishes.json` – all dishes with nutrition per serving
- `api/dishes/{slug}.json` – one dish with ingredients and steps

Health tags (per serving): sodium ≤ 400 mg, sugar ≤ 5 g, protein ≥ 20 g,
fiber ≥ 5 g, fat ≤ 10 g, calorie ≤ 300 kcal.

## Sources and credit

- Each dish is based on a recipe taught on [Panlasang Pinoy](https://panlasangpinoy.com/).
  Every dish links to its source page. Steps are rewritten in simple Tagalog.
- Brand mixes (Knorr, Magic Sarap, gata mix) were replaced with plain ingredients.
- Nutrition is an **estimate** from ingredient weights, using USDA FoodData Central and
  Philippine Food Composition Tables values. It is not lab tested.
- Servings follow the source page. When the source did not say, the dish description says the number is an estimate.
