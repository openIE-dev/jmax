"""Independent replay for the complete Asheville fixture. Uses Python's standard library."""
import json
import math
from pathlib import Path


def check(ok, label):
    if not ok:
        raise ValueError("Site study mismatch in " + label)


def near(a, b, label):
    check(type(a) in (int, float) and abs(a-b) < 1e-8, label)


def replay(s, result):
    check(result['schema'] == 'jmax.site.result.v1' and len(result['gateways']) == 3, 'schema')
    times = [0, 0, 0]
    for minute in range(s['period_min']):
        down = {w['system'] for w in s['outages'] if w['start_min'] <= minute < w['end_min']}
        mode = 2 if 'shared' in down else next((i for i, v in enumerate(('primary', 'backup')) if v not in down), 2)
        times[mode] += 1
    check(times == result['transport_min'] == [9855, 170, 55], 'outages')
    design, radio = s['design'], s['radio']
    wavelength = 299.792458 / radio['mhz']
    budget = radio['eirp_dbm'] + radio['rx_gain_dbi'] - radio['rx_loss_db'] - radio['reserve_db'] - radio['sensitivity_dbm']
    samples = 0
    for g, row in zip(s['gateways'], result['gateways'], strict=True):
        check(g['name'] == row['name'], 'name')
        capacity = [g['primary_kbps'], g['backup_kbps']]
        covered = good = 0
        for p, t, path in zip(g['profiles'], s['targets'], row['links'], strict=True):
            check(t['name'] == p['target'] == path['name'], 'path order')
            d, heights = p['distance_m'], p['terrain_m']
            n = len(heights)-1
            samples += n+1
            a, b = heights[0] + g['mast_m'], heights[-1] + t['mast_m']
            candidates = []
            for i, z in enumerate(heights[1:-1], 1):
                left, right = d*i/n, d*(n-i)/n
                gap = (a*right + b*left)/d - z - left*right*3/(8*6371000)
                radius = math.sqrt(wavelength/(1/left + 1/right))
                candidates.append((-math.sqrt(2)*gap/radius, i, gap, radius))
            v, index, clearance, r = max(candidates, key=lambda x: x[0])
            loss = 0 if v <= -0.78 else max(0, 6.9 + 20*math.log10(math.sqrt(1+(v-.1)**2) + v-.1))
            free = 10*math.log10((4*math.pi/wavelength)**2 * (d*d+(a-b)**2))
            margin = budget - loss - free
            for key, value in dict(distance_m=d, step_m=d/n, obstruction=index, clearance_m=clearance,
                                   fresnel_m=r, nu=v, diffraction_db=loss, free_space_db=free, margin_db=margin).items():
                near(path['link'][key], value, key)
            minutes = 0
            if margin >= 0:
                covered += 1
                for mode in range(2):
                    if capacity[mode] >= t['demand_kbps']:
                        capacity[mode] -= t['demand_kbps']
                        minutes += times[mode]
            service = minutes*100/s['period_min']
            meets = service >= design['min_service_pct']
            good += meets
            check(path['covered'] is (margin >= 0) and path['meets_target'] is meets, 'target')
            near(path['served_min'], minutes, 'minutes')
            near(path['service_pct'], service, 'service')
        daily = g['panel_w']*design['sun_hours']*design['efficiency']-design['load_w']*24
        hours = g['battery_wh']*design['usable_fraction']/design['load_w']
        cost = g['base_cost_usd'] + g['mast_m']*design['mast_usd_per_m'] + design['marker_usd']*len(s['targets'])
        reasons = [label for flag, label in [(not g['permission'], 'Access pending'),
                   (g['mast_m'] > g['limit_m'], 'Mount limit'), (daily < 0, 'Daily power deficit'),
                   (hours < design['autonomy_h'], 'Insufficient reserve'), (cost > design['budget_usd'], 'Over budget')] if flag]
        check(row['blocks'] == reasons, 'constraints')
        for k, v in dict(daily_wh=daily, autonomy_h=hours, installed_usd=cost, covered=covered, missing=0,
                         qualified=good, eligible=0 if reasons else good,
                         spare_primary_kbps=capacity[0], spare_backup_kbps=capacity[1]).items():
            near(row[k], v, k)
    check(samples == 5473, 'sample count')


if __name__ == '__main__':
    replay(json.loads(Path('corridor.json').read_text()), json.loads(Path('result.json').read_text()))
    print('PASS 18 profiles, 5473 terrain samples, 10080 service minutes and three installations')
