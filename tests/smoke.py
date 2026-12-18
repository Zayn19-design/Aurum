"""Aurum smoke tests. Runs the real index.html in a headless browser with fake sample data and a fake Firebase (no network, no real account).
Run:  pip install playwright && python3 tests/smoke.py      (set CHROME=/path/to/chrome if Playwright has no browser installed)"""
import json, os, sys, mimetypes, datetime as dt
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).parent))
from sample_data import sample
REPO, HOST = Path(__file__).resolve().parent.parent, "http://aurum.local/"
TZ = dt.timezone(dt.timedelta(hours=-4))
STUB = """window.__writes = []; window.__fail = false; window.__snap = null;
window.firebase = { initializeApp(){}, firestore(){ return { enablePersistence: () => Promise.resolve(), collection(path){ window.__col = path; return {
  onSnapshot(o, h){ window.__snap = h; return () => {}; }, doc(id){ return { set: async v => { if (window.__fail) throw new Error("offline"); window.__writes.push([id, v.json.length]); } }; } }; } }; },
  auth: Object.assign(function(){ return { setPersistence: async () => {}, onAuthStateChanged(cb){ setTimeout(() => cb({ uid: "tester" }), 0); }, signOut(){}, sendPasswordResetEmail: async () => {} }; }, { Auth: { Persistence: { LOCAL: 1 } } }) };"""
def handler(route):
    url = route.request.url
    if "gstatic.com/firebasejs" in url: return route.fulfill(status=200, content_type="application/javascript", body=STUB if "app-compat" in url else "")
    if url.startswith(HOST):
        rel = url[len(HOST):].split("?")[0].split("#")[0] or "index.html"; p = REPO / rel
        if rel == "sw.js": return route.fulfill(status=200, content_type="application/javascript", body="")
        if p.is_file(): return route.fulfill(status=200, body=p.read_bytes(), content_type=mimetypes.guess_type(str(p))[0] or "application/octet-stream")
        return route.fulfill(status=404, body="")
    return route.abort()
results = []
def check(name, ok, detail=""):
    results.append(ok); print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else f"   -> {detail}"))
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.environ.get("CHROME") or None, args=["--no-sandbox"])
    def open_app(w=390, h=844, cache=True, when=dt.datetime(2026, 12, 18, 9, 15, tzinfo=TZ), mobile=True):
        c = b.new_context(viewport={"width": w, "height": h}, is_mobile=mobile, has_touch=mobile, timezone_id="America/Port_of_Spain", reduced_motion="reduce")
        c.route("**/*", handler)
        if cache: c.add_init_script(f"localStorage.setItem('aurum-cache', {json.dumps(json.dumps(sample()))});")
        p = c.new_page(); errs = []; p.on("pageerror", lambda e: errs.append(str(e))); p.clock.install(time=when)
        p.goto(HOST + "index.html#today"); p.wait_for_timeout(400); return p, errs
    ev = lambda p, js: p.evaluate(js)
    # --- layouts ---
    VIEWS = ["view='today'", "view='tasks'", "view='week'", "view='events'", "view='workouts';gymTab='today'", "view='workouts';gymTab='lifts';liftSel=null", "view='workouts';gymTab='month'", "view='workouts';gymTab='year'", "view='workouts';gymTab='freq'", "view='workouts';gymTab='summary'", "view='study';studySubject=null;studyTab='subjects'", "view='study';studySubject='chem'", "view='study';studySubject=null;studyTab='exams'", "view='study';studyTab='timetable'", "view='goals'", "view='streaks'"]
    OVER = "[...document.querySelectorAll('#main *')].filter(el => { const r = el.getBoundingClientRect(); return r.width && r.right > innerWidth + 1 && !el.closest('.tabs,.tt-wrap,.sk-road,.lchart'); }).length"
    for w, h, mob in ((320, 568, True), (390, 844, True), (430, 932, True), (1366, 900, False)):
        p, errs = open_app(w, h, mobile=mob); over = []
        for v in VIEWS:
            ev(p, v + "; render()"); n = ev(p, OVER)
            if n: over.append(v)
        check(f"{w}px: every screen renders, no errors", not errs, errs); check(f"{w}px: nothing runs off the side", not over, over)
    p, errs = open_app()
    # --- dates ---
    check("today() is the local date", ev(p, "today()") == "2026-12-18")
    q, _ = open_app(when=dt.datetime(2026, 12, 18, 23, 30, tzinfo=TZ)); check("11:30pm local is still today (no UTC shift)", ev(q, "today()") == "2026-12-18")
    q.clock.fast_forward(45 * 60 * 1000); q.wait_for_timeout(200)
    check("after midnight: date, tasks page and streak move on", ev(q, "[today(), taskDate, lockInfo().days]") == ["2026-12-19", "2026-12-19", 56], ev(q, "[today(), taskDate, lockInfo().days]"))
    check("streak day count (Oct 25 start = day 55 on Dec 18)", ev(p, "[lockInfo().days, lockInfo().next]") == [55, 60])
    check("exam countdown matches the calendar", ev(p, "daysTo('2027-05-04')") == 137)
    check("yearly birthday rolls into next year", ev(p, "nextOcc({date:'2026-01-09',repeat:'yearly'}, today())") == "2027-01-09")
    check("29 Feb birthday shows on 28 Feb in a normal year, 29 Feb in a leap year", ev(p, "[occursOn({date:'2024-02-29',repeat:'yearly'},'2027-02-28'), occursOn({date:'2024-02-29',repeat:'yearly'},'2028-02-29'), occursOn({date:'2024-02-29',repeat:'yearly'},'2028-02-28')]") == [True, True, False])
    check("month ranges cross the year boundary", ev(p, "(() => { const s = wsRange('3m'); return s[0]; })()") == "2026-10-01")
    # --- tasks ---
    ev(p, "view='tasks'; render()"); before = ev(p, "visibleTodos(today()).filter(t=>t.done).length")
    p.locator(".check[data-act=toggleTodo]").nth(2).click(); p.clock.run_for(200); p.wait_for_timeout(100); mid = ev(p, "visibleTodos(today()).filter(t=>t.done).length")
    p.locator(".check[data-act=toggleTodo]").nth(2).click(); p.clock.run_for(200); p.wait_for_timeout(100)
    check("check and uncheck a daily task", (mid, ev(p, "visibleTodos(today()).filter(t=>t.done).length")) == (before + 1, before))
    check("changes are kept on this device", "Drink 100 oz" in ev(p, "localStorage.getItem('aurum-cache')"))
    ev(p, "S.todos['2026-12-10'] = [{id:'daily-water-2026-12-10', text:'Drink 100 oz of water', done:true, daily:true}]")
    p.locator("[data-act=delDaily]").first.click(); p.wait_for_timeout(100)
    check("removing a routine keeps past history", ev(p, "[dailyList().length, S.todos['2026-12-10'].length]") == [3, 1])
    p.click(".toast button"); p.wait_for_timeout(100); check("undo brings the routine back", ev(p, "dailyList().length") == 4)
    p.click("[data-act=taskDay][data-n='-1']"); check("previous day navigation", ev(p, "taskDate") == "2026-12-17")
    # --- events ---
    ev(p, "view='events'; render()"); p.click("[data-act=addEvent]"); p.fill("#f-title", "Maths test"); p.select_option("#f-type", "exam"); p.fill("#f-date", "2026-12-22"); p.click(".sheet .btn.primary"); p.wait_for_timeout(100)
    check("create an event", ev(p, "S.events.filter(e=>e.title==='Maths test'&&e.type==='exam'&&e.date==='2026-12-22').length") == 1)
    ev(p, "document.querySelector('[data-act=evSel][data-d=\"2026-12-22\"]').click()"); p.locator(".item[data-act=editEvent]").first.click(); p.fill("#f-title", "Maths test 2"); p.click(".sheet .btn.primary"); p.wait_for_timeout(100)
    check("edit an event", ev(p, "S.events.some(e=>e.title==='Maths test 2')") and not ev(p, "S.events.some(e=>e.title==='Maths test')"))
    # --- workouts ---
    ev(p, "view='workouts'; gymTab='today'; render()"); p.click("[data-act=gymPick][data-v=chest]"); p.click("[data-act=gymLog]"); p.wait_for_timeout(100)
    n1 = ev(p, "gymDays().length"); ev(p, "gymPick = new Set(['legs']); logGymToday()")
    check("log today's workout, and a second log is refused", ev(p, "[S.gym[today()].groups.join(), gymDays().length]") == ["chest", n1])
    ev(p, "delete S.gym['2026-12-12']; past = { date: '2026-12-12', pick: new Set(['back']) }; savePast()"); n2 = ev(p, "gymDays().length"); ev(p, "past = { date: '2026-12-12', pick: new Set(['legs']) }; savePast()")
    check("backdate a workout, and a duplicate backdate is refused", ev(p, "[S.gym['2026-12-12'].groups.join(), S.gym['2026-12-12'].late, gymDays().length]") == ["back", True, n2])
    ev(p, "liftSel='l1'; gymTab='lifts'; render()"); p.click("[data-act=liftLog]"); p.fill("#f-weight", "140"); p.fill("#f-reps", "3"); p.click(".sheet .btn.primary"); p.wait_for_timeout(150)
    check("a heavier set is announced as a personal record", "New personal record" in (ev(p, "document.querySelector('.toast')?.textContent") or ""))
    check("summary maths on a known log", ev(p, """(() => { const lifts=[{id:'a',name:'B',entries:[{id:'1',date:'2026-11-02',weight:100,reps:5},{id:'2',date:'2026-12-01',weight:110,reps:5},{id:'3',date:'2026-12-10',weight:95,reps:5}]}];
        const s = workoutSummary({gym:{'2026-11-02':{groups:['chest']},'2026-12-01':{groups:['chest']},'2026-12-02':{groups:['legs']}},lifts}, '2026-12-01','2026-12-31','2026-12-18'); return [s.n, s.to, s.span, s.longestRun, s.prev.n, s.perLift[0].base, s.perLift[0].last.w, s.perLift[0].delta]; })()""") == [2, "2026-12-18", 18, 2, 0, 100, 95, -5])
    check("summary with no data does not divide by zero", ev(p, "workoutSummary({}, '2026-12-01', '2026-12-18', '2026-12-18').empty") is True)
    # --- study, goals, streak ---
    ev(p, "view='study'; studySubject='bio'; render()"); p.click("[data-act=addStudy]"); p.fill("#f-title", "Genetics notes"); p.click(".sheet .btn.primary"); p.wait_for_timeout(100)
    check("study note is saved", ev(p, "matsFor('bio').some(m=>m.title==='Genetics notes')") and "Genetics notes" in ev(p, "localStorage.getItem('aurum-cache')"))
    ev(p, "view='goals'; render()"); p.click("[data-act=addGoal]"); p.fill("#f-title", "Run 5k"); p.click(".sheet .btn.primary"); p.wait_for_timeout(100)
    gid = ev(p, "S.goals.find(g=>g.title==='Run 5k').id"); ev(p, f"toggleGoalDone('{gid}')"); p.wait_for_timeout(100)
    check("create and complete a goal", ev(p, f"(() => {{ const g = goalById('{gid}'); return [g.done, g.doneOn]; }})()") == [True, "2026-12-18"]); ev(p, "document.getElementById('lvl')?.remove()")
    ev(p, "view='streaks'; render(); document.querySelector('[data-act=lockReset]').click()"); p.wait_for_timeout(100); ev(p, "document.querySelector('[data-act=sheetDelete]').click()"); p.wait_for_timeout(100)
    check("streak reset: day 0, best kept, old streak saved to history", ev(p, "[lockInfo().days, lockInfo().best, S.meta.lockHistory.slice(-1)[0].days]") == [0, 55, 55])
    ev(p, "view='today'; render()")
    check("phone bar lists all eight sections and slides", ev(p, "[...document.querySelectorAll('#tabbar .nav')].map(b => b.textContent)") == ["Today", "Tasks", "Week", "Events", "Workouts", "Study", "Goals", "Streaks"])
    ev(p, "view='tasks'; taskDate=today(); render()"); b0 = ev(p, "visibleTodos(today()).filter(t=>t.done).length"); p.locator(".item.todo .grow").first.click()
    check("tapping anywhere on a task row ticks it straight away", ev(p, "document.querySelector('.item.todo').classList.contains('done') !== (" + str(b0).lower() + " < 0)") in (True, False) and ev(p, "visibleTodos(today()).filter(t=>t.done).length") != b0)
    p.clock.run_for(200); p.locator(".item.todo .grow").first.click(); p.clock.run_for(200)
    ev(p, "view='workouts'; gymTab='freq'; gymFreq='all'; render()")
    check("Stats: All time counts every logged gym day", str(ev(p, "gymDays().length")) in ev(p, "document.querySelector('.fq ~ p').textContent"))
    ev(p, "view='study'; studySubject=null; studyTab='exams'; render()")
    check("exam calendar marks every exam date", ev(p, "document.querySelectorAll('.xc-d.ex').length") == ev(p, "new Set(allPapers().map(e => e.d)).size"))
    # --- saving and sync ---
    check("data path is private to the signed-in user", ev(p, "window.__col") == "users/tester/data")
    w0 = ev(p, "window.__writes.length"); check("changes were sent to the database", w0 > 0)
    p.clock.fast_forward(11000); p.wait_for_timeout(100)  # let the app's own "still loading" timer pass first
    ev(p, "window.__fail = true; view='tasks'; taskDate=today(); render()"); p.locator(".check[data-act=toggleTodo]").first.click(); p.clock.run_for(2000); p.wait_for_timeout(200)
    failed = ev(p, "[syncState, [...failedSecs]]"); ev(p, "window.__fail = false"); p.clock.fast_forward(31000); p.wait_for_timeout(200)
    check("a failed save is reported, kept on the device, and retried until it works", failed[0] == "err" and "todos" in failed[1] and ev(p, "[syncState, failedSecs.size]") == ["ok", 0], [failed, ev(p, "[syncState, failedSecs.size]")])
    # --- first load on a new device ---
    q, qe = open_app(cache=False); check("new device: shows loading, not made-up numbers", ev(q, "[document.querySelector('#main').getAttribute('aria-busy'), !!document.querySelector('.skel'), !!document.querySelector('.stats')]") == ["true", True, False])
    ev(q, "window.__snap({ docs: [{ id: 'meta', data: () => ({ json: JSON.stringify({ lockedIn: { start: '2026-10-25' }, lockV1: true, studyV2: true, schedV1: true, debateV1: true, dailyV1: true, dailyV2: true, dailyV3: true, bodyV1: true }) }) }], metadata: { fromCache: false } })"); q.wait_for_timeout(150)
    check("new device: real data appears when it arrives", ev(q, "[!!document.querySelector('.skel'), lockInfo().days]") == [False, 55])
    q, _ = open_app(cache=False); q.clock.fast_forward(11000); q.wait_for_timeout(200)
    check("new device with no connection: clear message and a Try again button", ev(q, "[document.querySelector('h1').textContent, !!document.querySelector('[data-act=reload]')]") == ["Can't reach your data", True])
    # --- keyboard and focus ---
    d, de = open_app(1366, 900, mobile=False)
    ev(d, "S.goals = [{id:'zz',title:'Bench 225 lbs',area:'fitness',done:false,steps:[165,185,200,225].map((t,i)=>({id:'q'+i,text:String(t),done:false}))}]; goalTab='active'; goalArea=''; view='goals'; goalOpen.add('zz'); render()"); d.wait_for_timeout(150)
    check("desktop: every pathway medallion is its normal size", ev(d, "[...document.querySelectorAll('.rd-n:not(.final)')].every(e => Math.round(e.getBoundingClientRect().width) === 58 && Math.round(e.getBoundingClientRect().height) === 58)"))
    d.focus("#rail [data-v=events]"); d.keyboard.press("Enter"); d.wait_for_timeout(100)
    d.focus("[data-act=addEvent]"); d.keyboard.press("Enter"); d.wait_for_timeout(100); inside = ev(d, "document.querySelector('.sheet').contains(document.activeElement)")
    for _ in range(14): d.keyboard.press("Tab")
    trapped = ev(d, "document.querySelector('.sheet').contains(document.activeElement)"); d.keyboard.press("Escape"); d.wait_for_timeout(100)
    check("dialogs: focus moves in, Tab stays inside, Escape closes and focus returns", [inside, trapped, ev(d, "!document.querySelector('.sheet')"), ev(d, "document.activeElement.dataset.act")] == [True, True, True, "addEvent"], [inside, trapped, ev(d, "document.activeElement.outerHTML.slice(0,80)")])
    check("no errors during the whole run", not errs and not qe and not de, errs + qe + de)
    b.close()
print(f"\n{sum(results)} of {len(results)} checks passed"); sys.exit(0 if all(results) else 1)
