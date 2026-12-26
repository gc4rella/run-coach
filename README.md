# Run Coach

A running dashboard that lives inside Claude. It reads your Garmin data live, works out how your training is going, and shows it beside notes that Claude writes for you as your coach.

![The dashboard with sample data](docs/preview.png)

Everything in the picture is made up. This repository contains no real person's data.

## What it shows

- **Today:** a green, amber or red call from your resting heart rate, HRV, sleep and body battery, with the coach's plan for the day.
- **This week:** what was planned and what you ran.
- **Trends:** fitness, fatigue and form, easy pace at a fixed heart rate, weekly volume, long runs, time in each zone, and running form.
- **The coach's notes:** priorities, race goals, a day-by-day plan, food and recipes, all written by Claude.

## Try it in two minutes

You need Python 3.9 or later and a browser. No Claude, no Garmin.

```bash
python3 tools/preview.py
```

Open <http://127.0.0.1:8000/preview/>. The preview draws the real page with sample data. It loads the D3 chart library from a public CDN.

## Use it with your own Garmin

You need a Claude plan with artifacts, and a Garmin connector in Claude. [docs/SETUP.md](docs/SETUP.md) has the steps, and [docs/COACH.md](docs/COACH.md) explains the notes that Claude writes.

## What's in here

| Path | What it is |
|---|---|
| `dashboard/index.html` | The page: layout, calculations and charts |
| `dashboard/targets.js` | Your goals and limits. The one file you need to edit |
| `dashboard/datasets.json` | Which Garmin questions the page asks |
| `docs/` | Setup, and the format of the coach's notes |
| `tools/`, `preview/` | Sample data, and the preview outside Claude |

## Your data

The page asks Garmin for your data each time you open it, through your own connector. The coach's notes are a file attached to your dashboard, and anyone you share the dashboard with can read them. Your notes and data don't belong in this repository, and `.gitignore` leaves out `coach.json`, `data/` and `sample/`.

## Limits

- The scores are simple rules of thumb. This is not medical advice.
- The page is written for running, in kilometres.
- This is an independent project. It is not made or endorsed by Garmin, Amazfit or Anthropic.

## License

[MIT](LICENSE)
