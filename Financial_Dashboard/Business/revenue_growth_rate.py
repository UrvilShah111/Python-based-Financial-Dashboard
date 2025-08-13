def calc_rev_growth_rate(cur_rev, prev_rev):
    if prev_rev == 0:
        return None
    return round(((cur_rev-prev_rev)/ prev_rev)*100, 2)

