# Set it up with your own Garmin

## 1. Connect Garmin to Claude

Garmin data reaches Claude through a connector, which you add in Claude's connector settings. Several exist, made by different people, and this repository doesn't include or recommend one. Before you choose, check who runs it and how it handles your Garmin sign-in.

The page was built with a connector that has these tools:

| Tool | Used for |
|---|---|
| `garmin_search_activities` | Runs |
| `garmin_get_daily_summaries` | Resting heart rate, stress, body battery |
| `garmin_get_sleep_summaries` | Sleep |
| `garmin_get_hrv_summaries` | Overnight HRV |
| `garmin_get_heart_rate_zones` | Zones |
| `garmin_get_fitness_age` | Fitness age |

If yours has other tool names or answers in another shape, step 3 asks Claude to adapt it. The only code that knows the shape is the set of `dash.loader` blocks at the start of the first long script in `dashboard/index.html`. To see the shape they expect, run `python3 tools/make_sample.py` and look in `sample/`.

## 2. Set your targets

Edit `dashboard/targets.js`: your race, your heart-rate ranges, your weekly volume. Every value in the file belongs to a made-up runner, so change them all. If you don't know a value, leave it and ask Claude for a sensible one in the next step.

## 3. Ask Claude to build it

Start a chat with your Garmin connector turned on. Attach `dashboard/index.html`, `dashboard/targets.js`, `dashboard/datasets.json` and `docs/COACH.md`, then send this:

> Make me a dashboard from these files, using the Data artifact type.
>
> 1. Store `index.html` and `targets.js` as the page's files, unchanged.
> 2. Create each dataset in `datasets.json`. Set `connector` to the name of my Garmin connector. First run each call yourself and compare the answer with the matching `dash.loader` in `index.html`. If the names or the shape differ, change the dataset and the loader, and nothing else.
> 3. Set the page's `start` and `end` parameters to the last 91 days.
> 4. Read my last three months from Garmin, ask me what you need to know, then write my first `coach.json` as `COACH.md` describes and attach it as the `coach` dataset.

The first time you open the dashboard, Claude asks for your permission to read from Garmin.

## 4. Keep the notes fresh

The charts update by themselves. The coach's notes change only when Claude rewrites them, so ask for that when you want it ("update my coach notes"), or set up a scheduled task.
