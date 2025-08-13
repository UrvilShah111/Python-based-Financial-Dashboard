def calc_churn (cust_lost, cust_at_beginning):
    if cust_at_beginning == 0:
        return None
    return round ((cust_lost/ cust_at_beginning)*100, 1)

    