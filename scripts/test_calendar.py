import json,unittest,datetime as dt
from pathlib import Path
from calendar_source import parse,select_calendar
ref=json.loads((Path(__file__).resolve().parents[1]/'data/reference.json').read_text())
end=dt.date.fromisoformat(ref['through'])
old={(end-dt.timedelta(days=i)).isoformat():0 for i in range(366)}
old.update(ref['active'])
tomorrow=(end+dt.timedelta(days=1)).isoformat()
new=dict(old);new.pop(min(new));new[tomorrow]=2
class Check(unittest.TestCase):
    def test_public(self):
        html='34 contributions in the last year'+''.join(f'<td data-date="{k}" data-level="{v}"></td>' for k,v in new.items())
        days,total=parse(html)
        self.assertEqual(select_calendar(old,days,total,'Public GitHub calendar',ref)[:2],(new,34))
        self.assertEqual(sum(v>0 for v in days.values()),10)
    def test_partial(self):
        visible={k:0 for k in new}
        for k in ['2026-01-01','2026-01-02','2026-12-17','2026-12-20','2026-12-21',tomorrow]:visible[k]=1
        days,total,_=select_calendar(old,visible,23,'API-visible activity',ref)
        self.assertEqual({k for k in days if days[k]},set(ref['active'])|{tomorrow})
        self.assertIsNone(total)
    def test_same_day(self):
        data=dict(old);data[max(data)]=4
        days,total,_=select_calendar(old,data,34,'Public',ref)
        self.assertEqual(sum(bool(v) for v in days.values()),9)
        self.assertEqual((days[max(days)],total),(4,34))
    def test_bad_source(self):
        with self.assertRaises(ValueError):parse('<html>Login</html>')
        with self.assertRaises(ValueError):select_calendar(new,old,33,'API',ref)
    def test_rollover(self):
        later={(end+dt.timedelta(days=i+1)).isoformat():0 for i in range(365)}
        self.assertEqual(select_calendar(old,later,0,'Public',ref)[:2],(later,0))
if __name__=='__main__':unittest.main()
