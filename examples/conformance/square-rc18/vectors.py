from workloads import edits

def vector(study, task, r, phase):
    if study == 'original':
        return edits(r)
    if study == 'confirm':
        return edits(r+33)
    if study != 'fresh':
        raise ValueError(study)
    # 7,425 distinct inputs per workload. Avoid DC and Nyquist frequencies
    # and keep the largest trial failure probability strictly below one.
    start = (phase*33+r)*25
    ids = range(start,start+25)
    if task == 'projection':
        return [i//2000*2048+i%2000 for i in ids]
    if task == 'delivery':
        return [i-4000 for i in ids]
    return ids
