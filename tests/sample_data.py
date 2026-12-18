"""Realistic sample data for previewing Aurum (fake, local only, never synced)."""
import json, random, datetime as dt

random.seed(7)
T = dt.date(2026, 12, 18)
ymd = lambda d: d.isoformat()

def sample():
    todos = {ymd(T): [
        {"id": f"daily-water-{ymd(T)}", "text": "Drink 100 oz of water", "done": True, "daily": True},
        {"id": f"daily-bible-{ymd(T)}", "text": "Read Bible", "done": True, "daily": True},
        {"id": f"daily-nojunk-{ymd(T)}", "text": "No junk food", "done": False, "daily": True},
        {"id": f"daily-chess-{ymd(T)}", "text": "Play one chess match", "done": False, "daily": True},
    ]}
    schedule = [
        {"id": "s1", "day": 0, "start": "16:30", "end": "17:30", "title": "Siewserran IT lessons", "color": "it"},
        {"id": "s2", "day": 2, "start": "12:00", "end": "12:30", "title": "Debate club", "color": "violet"},
        {"id": "s3", "day": 2, "start": "16:00", "end": "19:00", "title": "Ramdath Physics lessons", "color": "phys"},
        {"id": "s4", "day": 3, "start": "16:00", "end": "18:00", "title": "Gyshan Add Math lessons", "color": "addmath"},
        {"id": "s5", "day": 4, "start": "16:00", "end": "19:00", "title": "Ramdath Chemistry lessons", "color": "chem"},
        {"id": "s6", "day": 5, "start": "10:30", "end": "12:00", "title": "Neil Singh Biology lessons", "color": "bio"},
    ]
    events = [
        {"id": "e1", "title": "Chemistry test: organic", "date": "2026-12-21", "time": "08:30", "type": "exam", "notes": ""},
        {"id": "e2", "title": "Dentist", "date": "2026-12-23", "time": "15:00", "type": "appt", "notes": ""},
        {"id": "e3", "title": "Christmas lime", "date": "2026-12-25", "time": "", "type": "event", "notes": "Grandma's"},
        {"id": "e4", "title": "Mum", "date": "2026-01-09", "time": "", "type": "birthday", "repeat": "yearly", "notes": ""},
        {"id": "e5", "title": "School reopens", "date": "2027-01-05", "time": "", "type": "other", "notes": ""},
        {"id": "e6", "title": "Add Maths mock", "date": "2026-12-11", "time": "", "type": "exam", "notes": ""},
    ]
    split = [["chest", "tri", "shoulders"], ["back", "bi", "forearms"], ["legs", "abs"], ["chest", "back", "shoulders"], ["legs", "abs"]]
    gym, d, k = {}, dt.date(2026, 9, 1), 0
    while d < T:
        if d.weekday() != 6 and random.random() < 0.72:
            gym[ymd(d)] = {"groups": split[k % 5], "at": 0}; k += 1
        d += dt.timedelta(days=1)
    gym.pop(ymd(T), None)
    def entries(start, step, reps):
        out, w = [], start
        for m in range(9, 13):
            for day in (4, 18):
                out.append({"id": f"x{m}{day}{start}", "date": f"2026-{m:02d}-{day:02d}", "weight": w, "reps": reps}); w += step
        return out
    lifts = [
        {"id": "l1", "name": "Bench press", "cat": "upper", "entries": entries(95, 5, 8)},
        {"id": "l2", "name": "Incline dumbbell press", "cat": "upper", "entries": entries(30, 2.5, 10)},
        {"id": "l3", "name": "Lat pulldown", "cat": "upper", "entries": entries(90, 5, 10)},
        {"id": "l4", "name": "Bicep curl", "cat": "upper", "entries": entries(20, 2.5, 12)},
        {"id": "l5", "name": "Squat", "cat": "lower", "entries": entries(115, 10, 6)},
        {"id": "l6", "name": "Leg press", "cat": "lower", "entries": entries(180, 15, 10)},
    ]
    study = [
        {"id": "n1", "subject": "chem", "title": "Organic: naming + isomers", "notes": "Longest chain, lowest numbers, alphabetical prefixes.", "created": "2026-12-02"},
        {"id": "n2", "subject": "addmath", "title": "AP and GP word problems", "notes": "Start vs end of year deposits.", "created": "2026-12-11"},
        {"id": "n3", "subject": "bio", "title": "Genetics past paper Qs", "notes": "", "created": "2026-11-21"},
    ]
    goals = [
        {"id": "g1", "title": "Get grade 1s in all 8 CSEC subjects", "area": "school", "target": "2027-08-15", "why": "Open every CAPE door.", "created": "2026-11-14",
         "steps": [{"id": "a", "text": "Finish organic chemistry notes", "done": True, "created": "2026-11-29"},
                   {"id": "b", "text": "Do 5 Add Maths past papers", "done": True, "created": "2026-12-01"},
                   {"id": "c", "text": "Biology genetics revision", "done": False, "created": "2026-12-05"},
                   {"id": "d", "text": "IT SBA final check", "done": False, "created": "2026-12-08"}]},
        {"id": "g2", "title": "Bench press my bodyweight", "area": "fitness", "target": "2027-04-01", "why": "", "created": "2026-11-14",
         "steps": [{"id": "e", "text": "Hit 135 lb for 5", "done": True, "created": "2026-11-15"}, {"id": "f", "text": "Hit 145 lb for 3", "done": False, "created": "2026-11-15"}]},
        {"id": "g3", "title": "Reach 1500 rating in chess", "area": "personal", "created": "2026-11-20", "steps": []},
        {"id": "g4", "title": "Choose my CAPE subjects", "area": "school", "done": True, "doneOn": "2026-12-09", "created": "2026-11-14", "steps": []},
    ]
    meta = {"sample": False, "created": "2026-11-09", "studyV2": True, "lockV1": True, "schedV1": True, "debateV1": True,
            "dailyV1": True, "dailyV2": True, "dailyV3": True, "bodyV1": True,
            "lockedIn": {"start": "2026-10-25", "best": 55},
            "dailyTasks": [{"id": "water", "text": "Drink 100 oz of water"}, {"id": "bible", "text": "Read Bible"}, {"id": "nojunk", "text": "No junk food"}, {"id": "chess", "text": "Play one chess match"}],
            "dailySince": "2026-11-09",
            "body": {"height": 180, "weights": [{"date": "2026-11-09", "lb": 146.2}, {"date": "2026-12-01", "lb": 147.8}, {"date": "2026-12-15", "lb": 148.4}]},
            "cycle": {"date": "2026-12-14", "day": 1}}
    return {"todos": todos, "schedule": schedule, "events": events, "gym": gym, "study": study, "goals": goals,
            "streaks": [], "meta": meta, "health": {}, "lifts": lifts}

if __name__ == "__main__":
    print(json.dumps(sample())[:300])
