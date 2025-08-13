import numpy as np

try:
    import numpy_financial as npf
except ImportError:
    npf = None
    print("Warning: numpy_financial not found. Some calculations may use fallback methods or be unavailable.")

# NPV calc
def calc_npv(rate, cf):
    """
    Calculates the Net Present Value (NPV) of a series of cash flows.

    Args:
        rate (float): The discount rate (as a decimal, e.g., 0.05 for 5%).
        cf (list): A list of cash flows, where cf[0] is the initial investment (negative)
                   and subsequent values are future cash flows.

    Returns:
        float: The calculated NPV, rounded to one decimal place.
    """
    if npf:
        # numpy_financial's npv function expects the rate first, then cash flows.
        # It assumes the first cash flow is at time 0.
        return round(npf.npv(rate, cf), 1)
    else:
        # Fallback manual calculation for NPV
        # Assumes cf[0] is at time 0, cf[1] at time 1, etc.
        return round(sum(val / (1 + rate)**i for i, val in enumerate(cf)), 1)

# IRR calc
def calc_irr(cf):
    """
    Calculates the Internal Rate of Return (IRR) for a series of cash flows.

    Args:
        cf (list): A list of cash flows, where cf[0] is the initial investment (negative)
                   and subsequent values are future cash flows.

    Returns:
        float: The calculated IRR (as a decimal), rounded to one decimal place.
               Returns None if numpy_financial is not available and no fallback is implemented.
    """
    if npf:
        return round(npf.irr(cf), 1)
    else:
        # A robust fallback for IRR is complex and typically requires numerical methods.
        # For simplicity, returning None if numpy_financial is not available.
        print("Error: numpy_financial is required for IRR calculation and is not installed.")
        return None

# ROI calc
def calc_roi(gain_inv, coi):
    """
    Calculates the Return on Investment (ROI).

    Args:
        gain_inv (float): The gain from the investment.
        coi (float): The cost of the investment.

    Returns:
        float: The calculated ROI in percentage, rounded to one decimal place.
               Returns 0 if cost of investment is 0 to avoid division by zero.
    """
    if coi == 0:
        return 0
    return round(((gain_inv - coi) / coi) * 100, 1)

# BEP Calc
def calc_bep(fixed_costs, selling_price_per_unit, variable_cost_per_unit):
    """
    Calculates the Break-Even Point (BEP) in units.

    Args:
        fixed_costs (float): Total fixed costs.
        selling_price_per_unit (float): Selling price of one unit.
        variable_cost_per_unit (float): Variable cost to produce one unit.

    Returns:
        float: The calculated Break-Even Point in units, rounded to one decimal place.
               Returns None if selling price is less than or equal to variable cost.
    """
    if selling_price_per_unit <= variable_cost_per_unit:
        # Contribution margin is zero or negative, break-even cannot be reached.
        return None
    return round(fixed_costs / (selling_price_per_unit - variable_cost_per_unit), 1)

# Payback period Calc
def payback_calc(cf):
    """
    Calculates the Payback Period for a series of cash flows.

    Args:
        cf (list): A list of cash flows, where cf[0] is the initial investment (negative)
                   and subsequent values are future cash flows.

    Returns:
        float: The payback period, rounded to one decimal place.
               Returns None if the investment never recovers.
    """
    cf = np.array(cf, dtype=float)
    cumulative = np.cumsum(cf)
    
    # Find the first index where cumulative cash flow is non-negative
    recovered_indices = np.where(cumulative >= 0)[0]

    if recovered_indices.size == 0:
        return None # Investment never recovers
    
    # If the first cumulative positive is exactly at an integer period
    if cumulative[recovered_indices[0]] == 0 and recovered_indices[0] > 0:
        return float(recovered_indices[0])
    
    # If the investment breaks even between periods
    if recovered_indices[0] > 0:
        # Linear interpolation for fractional payback period
        prev_cumulative = cumulative[recovered_indices[0] - 1]
        current_cash_flow = cf[recovered_indices[0]]
        
        # Payback period = (period before recovery) + (amount still needed / cash flow in recovery period)
        payback = (recovered_indices[0] - 1) + (abs(prev_cumulative) / current_cash_flow)
        return round(payback, 1)
    else:
        # If recovery happens in the first period or at time 0 (initial cash flow is positive)
        return round(float(recovered_indices[0]), 1)



'''
import numpy as np

try:
    import numpy_financial as npf
except ImportError:
    npf = None

#NPV calc
def calc_npv(rate, cf):
    if npf :
        return round (npf.npv(rate, cf, ), 1)
    
    else:
        return round(sum(val/(1+rate) ** i for i, val in enumerate(cf)), 1)
    
#IRR calc     
def calc_irr(cf):
    if npf:
        return round(npf.irr(cf), 1)
    else:
        return round(npf.irr(cf), 1) 


#ROI calc
def calc_roi(gain_inv, coi):
    if coi == 0:
        return 0
    return round((gain_inv-coi)/ coi * 100,1)

#BEP Calc
def calc_bep(fixed, per_unit_cost, per_unit_price, var_cost_unit):
    if per_unit_price <= var_cost_unit:
        return None
    return round(fixed/ (per_unit_price - var_cost_unit), 1)

#Payback period Calc
def payback_calc(cf):
    cf = np.array(cf, dtype = float )
    cumulative = np.cumsum(cf)
    recovered = np.where(cumulative >=0) [0]

    if recovered.size == 0:
        return None
    return round(recovered[0], 1)
'''

