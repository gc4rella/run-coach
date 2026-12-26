# The coach's notes

`coach.json` holds everything on the page that is judgment and not measurement. Claude writes it, and the page only displays it. For a complete example, run `python3 tools/make_sample.py` and open `sample/coach.json`.

## Rules for writing it

Give Claude these rules with the format below.

- Read the last three months from Garmin before you write. Never invent a measurement.
- Respect the limits in `targets.js`. If two morning signs are off, plan an easy day.
- At most one or two hard sessions a week, never on consecutive days, and a lighter week every fourth week.
- Say when you are guessing, and ask under `questions` for what you need to know.
- If the runner mentions pain, illness or a medical condition, don't plan around it. Suggest that they see a professional.
- Write plain, short sentences.

## Format

Dates are `YYYY-MM-DD`. Leave out any part you don't use, and the page shows a dash or an empty section.

| Key | What it holds |
|---|---|
| `updated` | When it was written, as an ISO date and time |
| `headline`, `window` | One or two sentences for the top of the page, and the dates the notes cover |
| `status`, `statusTone`, `trainingStart` | A short label, `ok`, `warn` or `bad`, and the first day of training. With a start date and a race, the label shows the phase and week |
| `goal` | `race`, `date`, `distanceKm`, `targetSec`, `targetPace`, `currentEstSec`, `currentPace`, `estimateNote` |
| `phases` | List of `name`, `start`, `end`, `km`, `focus` |
| `bigGoal` | A second, bigger race: `race`, `date`, `distanceKm`, `note`, `goals` (one or two of `sec`), `projSec`, `projNote`, `phases` (as above, with an optional `short` name), `milestones` (`date`, `what`, `target`, and later `status` as `done` or `missed`, and `result`) |
| `priorities` | List of `title`, `detail` |
| `assessment`, `strengths`, `watch`, `questions` | Lists of sentences |
| `dayPlan` | `title`, `intro`, `days`, `speeds` (`effort`, `pace`, `speed`), `tips`, `food` |
| `dayTypes` | One for each of `Easy`, `Threshold`, `Intervals`, `Long` and `Rest`: `type`, `garmin`, `hr`, `guardrail`, `preRun`, and `lunch` and `dinner` as lists of recipe ids |
| `planTotal`, `garminRules`, `paces` | A sentence, a list of sentences, and a list of `zone`, `pace`, `hr`, `use` |
| `nutrition` | List of `title`, `detail` |
| `recipeNote`, `recipes` | A sentence, and a list of `id`, `name`, `meal`, `minutes`, `kcal`, `carbs`, `protein`, `fat`, `fits` (from `Quality`, `Long`, `Easy`, `Rest`), `ingredients`, `method` |
| `body` | Optional body scans, newest first: `note`, `targets`, `ranges`, `measurements`, `insights` |
| `secondWatch` | Optional data from an Amazfit watch, newest first: `note`, `days` (`date`, `ready`, `hrv`, `hrv_base`, `rhr`, `rhr_base`, `sleep_min`, `sleep_score`, `biocharge`), `insights` |

Two details in `dayPlan.days` matter, because the page reads them:

- `day` is written like `Sat 26 Dec`. The page matches it to today's date.
- `why` can end with `Lunch: ….` and `Dinner: ….`, and the page shows the meals on their own lines. Start `session` with a word such as Rest, Easy, Quality or Long.
