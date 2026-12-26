#!/usr/bin/env python3
"""Make sample data for a runner who doesn't exist.

Nothing here comes from a real person: every value is drawn from a random
generator with a fixed seed, around numbers picked for the example. The files
have the same shape as the answers of the Garmin connector, so the dashboard
reads them exactly as it reads real data.

  python3 tools/make_sample.py [--out sample] [--today YYYY-MM-DD]
"""
import argparse
import datetime as dt
import json
import random
from pathlib import Path

WEEKS = 27


def build(today: dt.date) -> dict:
    rnd = random.Random(7)
    iso = lambda d: d.isoformat()
    monday = today - dt.timedelta(days=today.weekday())
    first = monday - dt.timedelta(weeks=WEEKS - 1)

    runs = []

    def run(day, km, kind, fitness):
        if day > today:
            return
        # Speed at a given heart rate improves slowly over the block.
        hr = {"easy": rnd.gauss(146, 4), "long": rnd.gauss(149, 3), "tempo": rnd.gauss(164, 3), "vo2": rnd.gauss(166, 3)}[kind]
        ref_pace = 6.55 - 0.55 * fitness + rnd.gauss(0, 0.08)      # min/km at 148 bpm
        speed = 1000 / (ref_pace * 60) * hr / 148
        secs = km * 1000 / speed
        split = {"easy": (.18, .66, .14, .02, 0), "long": (.10, .64, .23, .03, 0),
                 "tempo": (.10, .30, .20, .37, .03), "vo2": (.14, .32, .14, .20, .20)}[kind]
        cadence = 163 + 4 * fitness + (5 if kind in ("tempo", "vo2") else 0) + rnd.gauss(0, 1.3)
        per_km = {"easy": 8.5, "long": 9.2, "tempo": 14, "vo2": 17}[kind]
        row = {
            "activityId": 1000000 + len(runs), "activityName": {"easy": "Easy run", "long": "Long run", "tempo": "Tempo run", "vo2": "Intervals"}[kind],
            "startTimeLocal": f"{iso(day)} 07:{rnd.randint(10, 50)}:00", "distance": round(km * 1000, 1), "duration": round(secs, 1),
            "averageSpeed": round(speed, 3), "averageHR": round(hr), "maxHR": round(hr + rnd.uniform(9, 20)), "avgPower": round(speed * 88 + rnd.gauss(0, 4)),
            "averageRunningCadenceInStepsPerMinute": round(cadence, 1), "avgGroundContactTime": round(268 - 12 * fitness + rnd.gauss(0, 4), 1),
            "avgStrideLength": round(speed * 60 / cadence * 100, 1), "avgVerticalRatio": round(8.9 - 0.6 * fitness + rnd.gauss(0, 0.15), 2),
            "elevationGain": round(km * rnd.uniform(3, 9)), "activityTrainingLoad": round(km * per_km + rnd.gauss(0, 5), 1),
            "aerobicTrainingEffect": round({"easy": 2.8, "long": 3.5, "tempo": 3.7, "vo2": 3.4}[kind] + rnd.gauss(0, .15), 1),
            "anaerobicTrainingEffect": 2.4 if kind == "vo2" else 0.3,
            "trainingEffectLabel": {"easy": "AEROBIC_BASE", "long": "AEROBIC_BASE", "tempo": "LACTATE_THRESHOLD", "vo2": "VO2MAX"}[kind],
        }
        for i, share in enumerate(split, 1):
            row[f"hrTimeInZone_{i}"] = round(secs * share)
        runs.append(row)

    for w in range(WEEKS):
        mon = first + dt.timedelta(weeks=w)
        fit = w / (WEEKS - 1)
        scale = 0.72 if w % 4 == 3 else 1.0                            # every fourth week is lighter
        run(mon + dt.timedelta(days=1), rnd.uniform(6, 7.5) * scale + 1.5 * fit, "easy", fit)
        run(mon + dt.timedelta(days=3), rnd.uniform(6.5, 8) * scale + fit, "tempo" if w % 2 else "vo2", fit)
        if w % 5 != 2:
            run(mon + dt.timedelta(days=4), rnd.uniform(5, 6.5) * scale, "easy", fit)
        run(mon + dt.timedelta(days=6), (10 + 6.5 * fit) * scale, "long", fit)

    days, sleeps, hrvs, recent = [], [], [], []
    for i in range((today - first).days + 1):
        d = first + dt.timedelta(days=i)
        fit = i / (WEEKS * 7)
        bad = rnd.random() < 0.06                                     # the odd rough night
        hrv = round(rnd.gauss(55 + 3 * fit, 4) - (15 if bad else 0))
        recent = (recent + [hrv])[-7:]
        asleep = max(4.6, rnd.gauss(7.3, 0.55) - (1.7 if bad else 0)) * 3600
        days.append({
            "calendarDate": iso(d), "movement": {"steps": {"value": rnd.randint(5200, 15500)}},
            "heartRate": {"restingValue": round(rnd.gauss(62 - 2.5 * fit, 1.1) + (6 if bad else 0))}, "stress": {"avgLevel": rnd.randint(22, 41)},
            "bodyBattery": {"maxValue": rnd.randint(38, 55) if bad else rnd.randint(66, 97), "minValue": rnd.randint(9, 29)},
            "intensityMinutes": {"vigorous": rnd.randint(0, 45), "moderate": rnd.randint(0, 40)}, "calories": {"burnedTotal": rnd.randint(2050, 2900)},
        })
        sleeps.append({
            "calendarDate": iso(d), "sleepTimeSeconds": round(asleep), "deepSleepSeconds": round(asleep * .17), "remSleepSeconds": round(asleep * .22),
            "lightSleepSeconds": round(asleep * .61), "awakeSleepSeconds": rnd.randint(300, 2400), "avgHeartRate": rnd.randint(60, 67),
            "sleepScores": {"overall": {"value": rnd.randint(45, 62) if bad else rnd.randint(70, 91)}}, "sleepNeed": {"actual": 465},
        })
        hrvs.append({"calendarDate": iso(d), "lastNightAvg": hrv, "weeklyAvg": round(sum(recent) / len(recent)),
                     "status": "UNBALANCED" if bad else "BALANCED", "baseline": {"balancedLow": 46, "balancedUpper": 68}})

    return {
        "runs": {"results": runs}, "days": {"data": days}, "sleep": {"results": sleeps}, "hrv": {"hrvSummaries": hrvs},
        "zones": {"results": [{"sport": "RUNNING", "trainingMethod": "HR_MAX_BASED", "zone1Floor": 98, "zone2Floor": 128, "zone3Floor": 152, "zone4Floor": 162,
                               "zone5Floor": 176, "maxHeartRateUsed": 194, "lactateThresholdHeartRateUsed": 170, "restingHeartRateUsed": 60}]},
        "fitage": {"fitnessAge": 33.4, "chronologicalAge": 38, "achievableFitnessAge": 31.0},
        "coach": coach(today, monday, days, rnd),
    }


def coach(today, monday, days, rnd):
    at = lambda weeks, day=0: (monday + dt.timedelta(weeks=weeks, days=day)).isoformat()
    phase = lambda name, a, b, km, focus, **kw: {"name": name, "start": at(a), "end": at(b, -1), "km": km, "focus": focus, **kw}
    label = lambda d: f"{d:%a} {d.day} {d:%b}"
    week = [
        ("Rest day", "Recover from Sunday. Lunch: Lentil and rice bowl. Dinner: Salmon with potatoes."),
        ("Easy 7 km, heart rate 138 to 150", "Keep it relaxed. Lunch: Lentil and rice bowl. Dinner: Chicken fried rice."),
        ("Rest or 30 min walk", "Fresh legs for tomorrow. Lunch: Tomato omelette. Dinner: Chicken fried rice."),
        ("Quality: 3 x 8 min at threshold", "The one hard session this week. Lunch: Chicken fried rice. Dinner: Salmon with potatoes."),
        ("Easy 6 km with 4 strides", "Loosen up after yesterday. Lunch: Lentil and rice bowl. Dinner: Tomato omelette."),
        ("Rest day", "Eat well for tomorrow. Lunch: Lentil and rice bowl. Dinner: Chicken fried rice."),
        ("Long 16 km easy", "Practise taking a gel at 50 min. Lunch: Chicken fried rice. Dinner: Salmon with potatoes."),
    ]
    plan = [{"day": label(monday + dt.timedelta(days=i)), "session": s, "why": w} for i, (s, w) in enumerate(week * 2)]
    second = [{"date": d["calendarDate"], "ready": rnd.randint(62, 90), "hrv": rnd.randint(48, 66), "hrv_base": 57,
               "rhr": d["heartRate"]["restingValue"] + rnd.choice([-1, 0, 1]), "rhr_base": 61, "sleep_min": rnd.randint(385, 485),
               "sleep_score": rnd.randint(68, 90), "biocharge": rnd.randint(64, 95)} for d in reversed(days[-30:])]
    recipe = lambda id, name, meal, mins, kcal, c, p, f, fits, ing, how: {"id": id, "name": name, "meal": meal, "minutes": mins, "kcal": kcal, "carbs": c,
                                                                       "protein": p, "fat": f, "fits": fits, "ingredients": ing, "method": how}
    return {
        "updated": dt.datetime.combine(today, dt.time(6, 30)).isoformat() + "Z",
        "headline": "Sample data for a runner who doesn't exist. Base fitness is rising, sleep is the easiest place to gain, and this week has one hard session.",
        "window": f"{days[0]['calendarDate']} to {today.isoformat()}",
        "status": "On track", "statusTone": "ok", "trainingStart": at(-8),
        "goal": {"race": "Lakeside Half", "date": at(9, 6), "distanceKm": 21.1, "targetSec": 6900, "targetPace": "5:27/km", "currentEstSec": 7200,
                 "currentPace": "5:41/km", "estimateNote": "Estimated from easy pace at a fixed heart rate and recent threshold runs."},
        "phases": [phase("Base", -8, 0, "25 to 32 km", "Easy volume"), phase("Build", 0, 5, "32 to 40 km", "Threshold and longer long runs"),
                   phase("Peak", 5, 8, "38 to 42 km", "Goal pace"), phase("Taper", 8, 10, "20 to 28 km", "Freshen up")],
        "priorities": [{"title": "Keep easy days easy", "detail": "Stay under 150 bpm, and walk the hills if you have to."},
                       {"title": "Protect the long run", "detail": "Add about 1 km a week, with a shorter one every fourth week."},
                       {"title": "Go to bed earlier", "detail": "Half an hour more sleep would do more than an extra run."}],
        "assessment": ["Volume has grown steadily, with a lighter week every fourth week.", "Easy pace at the same heart rate keeps improving, which is what base training should do.",
                       "The gap to the goal is about five minutes, and there is time to close it."],
        "strengths": ["Consistent weeks", "Long run growing at a sensible rate"], "watch": ["Short nights before hard sessions", "Cadence drops when tired"],
        "questions": ["How did the last threshold session feel, from 1 to 10?", "Is there a day this week when you can't run?"],
        "dayTypes": [
            {"type": "Easy", "garmin": "Base, Recovery", "hr": "138 to 150 bpm", "guardrail": "Slow down above 153", "preRun": "Nothing needed under an hour", "lunch": ["lentil"], "dinner": ["omelette", "chicken"]},
            {"type": "Threshold", "garmin": "Threshold, Tempo", "hr": "162 to 170 bpm", "guardrail": "Stop if you can't hold the pace", "preRun": "A banana 45 min before", "lunch": ["chicken"], "dinner": ["salmon"]},
            {"type": "Intervals", "garmin": "VO2 max, Anaerobic", "hr": "Up to 180 bpm", "guardrail": "Full recovery between reps", "preRun": "A banana 45 min before", "lunch": ["chicken"], "dinner": ["salmon"]},
            {"type": "Long", "garmin": "Long run", "hr": "140 to 153 bpm", "guardrail": "Finish feeling you could go on", "preRun": "Toast and honey", "lunch": ["chicken"], "dinner": ["salmon"]},
            {"type": "Rest", "garmin": "Rest", "hr": "None", "guardrail": "A walk is fine", "lunch": ["lentil"], "dinner": ["omelette"]}],
        "planTotal": "Follow your watch's suggestions, inside these limits.",
        "garminRules": ["No hard session the day after a hard session.", "Two warning signs in the morning mean an easy day, whatever the watch says.", "One long run a week."],
        "paces": [{"zone": "Easy", "pace": "5:50 to 6:25/km", "hr": "138 to 150", "use": "Most runs"}, {"zone": "Goal pace", "pace": "5:27/km", "hr": "About 162", "use": "Peak phase"},
                  {"zone": "Threshold", "pace": "5:10 to 5:20/km", "hr": "162 to 170", "use": "Once a week"}],
        "nutrition": [{"title": "Before hard and long runs", "detail": "Eat carbohydrates you know well, two to three hours before."},
                      {"title": "After running", "detail": "Have a normal meal with protein within a couple of hours."},
                      {"title": "On race day", "detail": "Use only what you have practised on long runs."}],
        "recipeNote": "Three simple examples. Values are rough estimates per portion.",
        "recipes": [
            recipe("lentil", "Lentil and rice bowl", "Lunch", 25, 560, 88, 24, 11, ["Easy", "Rest"], "Rice, cooked lentils, carrot, spinach, olive oil, lemon.", "Cook the rice, warm the lentils with the vegetables, then dress with oil and lemon."),
            recipe("chicken", "Chicken fried rice", "Lunch", 20, 690, 95, 38, 16, ["Quality", "Long", "Easy"], "Cooked rice, chicken, egg, peas, spring onion, soy sauce.", "Fry the chicken, add the egg, then the rice and vegetables."),
            recipe("salmon", "Salmon with potatoes", "Dinner", 35, 640, 58, 37, 27, ["Quality", "Long"], "Salmon, potatoes, green beans, olive oil.", "Roast the potatoes, add the salmon for the last 12 minutes, steam the beans."),
            recipe("omelette", "Tomato omelette", "Dinner", 15, 430, 32, 26, 21, ["Rest", "Easy"], "Eggs, tomatoes, bread, olive oil.", "Soften the tomatoes, pour in the eggs, serve with the bread.")],
        "bigGoal": {
            "race": "Harbour Marathon", "date": at(34, 6), "distanceKm": 42.195, "note": "The marathon block starts after a short recovery from the half.",
            "goals": [{"sec": 14700}, {"sec": 14400}], "projSec": 15300, "projNote": "Projected from the current half marathon estimate.",
            "phases": [phase("Half marathon block", -8, 10, "25 to 42 km", "Speed and threshold", short="Half"), phase("Recovery", 10, 13, "15 to 25 km", "Easy running", short="Rest"),
                       phase("Marathon base", 13, 21, "32 to 45 km", "Volume", short="Base"), phase("Marathon build", 21, 32, "42 to 55 km", "Long runs at goal pace", short="Build"),
                       phase("Taper", 32, 35, "20 to 35 km", "Freshen up")],
            "milestones": [{"date": at(-3, 6), "what": "First 14 km long run", "target": "Easy effort", "status": "done", "result": "felt easy"},
                           {"date": at(4, 6), "what": "10 km time trial", "target": "Under 52:00"}, {"date": at(9, 6), "what": "Lakeside Half", "target": "Under 1:55"},
                           {"date": at(28, 6), "what": "Longest run", "target": "32 km"}]},
        "secondWatch": {"note": "Optional. Fill this in only if you wear a second watch.", "days": second,
                        "insights": ["Both watches agree on resting heart rate to within a beat.", "The two HRV scales differ, so compare the trends and not the values."]},
        "body": {"note": "Optional. Made-up scans, to show the layout.", "targets": {"weight": "68 kg", "bf": "19%"},
                 "ranges": {"weight": "56 to 75", "bf_pct": "14 to 24", "bmi": "18.5 to 25"},
                 "measurements": [{"date": at(-2), "weight": 69.4, "bf_pct": 20.1, "fm": 13.9, "ffm": 55.5, "smm": 29.8, "pa": 6.1, "bmr": 1570, "bmi": 23.5},
                                  {"date": at(-12), "weight": 70.6, "bf_pct": 21.3, "fm": 15.0, "ffm": 55.6, "smm": 29.7, "pa": 6.0, "bmr": 1572, "bmi": 23.9}],
                 "insights": ["Weight is drifting down while muscle holds, so there is no need to eat less."]},
        "dayPlan": {"title": "Next two weeks, day by day", "intro": "Swap days if you need to, but keep an easy day between hard ones.", "days": plan,
                    "speeds": [{"effort": "Easy", "pace": "6:15/km", "speed": "9.6 km/h"}, {"effort": "Threshold", "pace": "5:15/km", "speed": "11.4 km/h"}],
                    "tips": ["Set the treadmill to a 1% slope to stand in for wind."], "food": ["Add a portion of carbohydrates the evening before the long run."]},
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent.parent / "sample")
    ap.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today())
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    for name, data in build(a.today).items():
        (a.out / f"{name}.json").write_text(json.dumps(data, indent=1) + "\n")
    print(f"Sample data written to {a.out}")


if __name__ == "__main__":
    main()
