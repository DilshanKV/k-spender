# K-Spender

A free expense tracker and group money splitter. Plain HTML, CSS and JavaScript in one file, no framework, no server. Hosted on GitHub Pages from the root of `main`. Works offline as an installed app.

## Where things are

| Path | What it is |
|---|---|
| `src/app.html` | **The app. Edit this one.** |
| `src/about.html` | **The overview page. Edit this one.** |
| `index.html`, `about/index.html` | Built files. Never edit by hand |
| `about/*.webp` | App pictures on the overview page |
| `sw.js` | Offline support. Network first, saved copy as fallback. Must leave `about/` alone |
| `count.js` | Unchanged copy of GoatCounter's script |
| `tools/build.py` | Makes the built files |
| `tests/` | Browser tests |

## Every change

1. Edit `src/`.
2. `python tools/build.py`. Without it the live site does not change. If a built file is edited by hand, its security rule no longer matches and the browser blocks the app.
3. `python tests/run_all.py`, or only some: `python tests/run_all.py groups expenses`.
   First time: `pip install playwright`, then `playwright install chromium`.
4. Take screenshots at 390 px (phone), 320 px and 1280 px, in dark and light, and look at them.
5. Commit `src/` and the built files together. Pushing to `main` updates the live site.

## Rules that must not break

- **People's data stays readable.** It is in localStorage `expense-tracker-v1` (second copy in IndexedDB), theme in `expense-tracker-look`. Never rename these keys. `clean()` checks and upgrades old data and backups; extend it when adding a field, and give the field a safe default.
- **Money is whole cents.** Split with `allocate()` so the parts always add up. Never use decimals for money.
- **Every name, note and id goes through `esc()`** before it is put into HTML.
- **Nothing leaves the device** except the visit count. No outside scripts, fonts or pictures. The rule in `tools/build.py` enforces this; do not loosen it.
- **This repository is public.** Never commit backups, group files, exports, passwords or keys.
- Change data through `commit(fn, message)`, which saves, redraws and offers Undo.

## How the code works

- `S` is the saved data, `ui` is what is on screen, `render()` draws everything, `go()` draws and scrolls up.
- Clicks: `data-act="name"` calls `A.name(element)`. Forms: `sheet(title, html, {ok, onOk, init, ...})`; `onOk` returns a message to refuse.
- Pages: `vHome`, `vExpenses`, `vSplit`, `vLent`, `vMore` (Settings), `vCats`, `vFriends`. Group tabs are in `GT`.
- Dates are text, `YYYY-MM-DD`. Helpers: `today`, `addD`, `range`, `shift`, `stepMonth`, `dt`, `dayName`.
- `groupFile()` and `importGroup()` move one group between phones. The person importing picks who they are, and becomes `me`.

## Decisions already made (ask before changing)

- Name is **K-Spender**. Not tied to any country.
- Default look is dark with real black and yellow `#FFC72C`. Font is Manrope.
- **Home is only a summary:** this month's total, a plain chart of the last 7 days (no categories), You get and You owe, up to 3 groups with what needs attention, last 3 expenses.
- **Expenses page:** Year shows 12 months, a month shows every date, a day shows its expenses. Dates without spending get a normal card. Dates still to come go last, under "Later this month". With one category chosen, only matches show.
- **Sub categories:** optional, one level only. A category holds `subs:[{id,name}]`; an expense, shared expense or fund payment holds `sub` (an id of its own category, else null; `clean()` checks it). Pick or add one in the Add forms under the chosen category; rename and delete them in Settings, Categories. Deleting one keeps its expenses in the category. Group files carry only the ones the group uses, matched by name on import.
- **Expenses, Categories:** a ring and a list. A category with sub categories opens its own ring; a sub category opens its expenses. The cross on the "Only" button goes back one step at a time.
- **Date button:** `showPicker()` is refused when the app sits inside another site's frame (as in Claude), so the browser's own invisible calendar icon must keep covering the whole button.
- Bottom bar: Home, Expenses, +, Split, Lent. Settings is at the top of Home on phones. Categories and Friends are in Settings.
- "Count my share in my own expenses" is **off** by default.
- Payers are picked directly from the friend list; each picked person gets an amount box.
- Friends are always picked from the searchable list. It floats over the form and never makes the form longer.
- In monthly groups each month is settled on its own. Only what is left in the common fund moves to the next month. The common fund and month by month are separate choices.
- A month can start on any day from 1 to 28.
- Money lent is separate from expenses and groups.
- Group cards name up to 3 people; bigger groups show 2 names and "+N more".
- One default currency is chosen from a list. Extra currencies have an exchange rate.
- Phones get the app's own date box and number keys, because iPhones draw date fields too wide.

## Writing in the app

Short, simple English, like talking to a friend. Buttons say what they do ("Mark paid", "Save group file"). Errors say what is wrong and what to do. No technical words.

## Also update

- The overview page when a feature or button name changes.
- `README.md` when the way to install or update changes.
- `count.js` names start with `k-spender`, because the same GoatCounter account counts other apps.
