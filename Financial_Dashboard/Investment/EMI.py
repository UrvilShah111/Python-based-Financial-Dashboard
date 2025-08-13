import numpy as np

def emi_calc(principal, rate, tenure_months):
    """
    Calculates the Equated Monthly Installment (EMI) for a loan.

    Args:
        principal (float): The total loan amount.
        rate (float): The annual interest rate (in percentage).
        tenure_months (float): The loan tenure in months.

    Returns:
        float: The calculated EMI, rounded to one decimal place.
    """
    # Convert annual percentage rate to monthly decimal rate
    monthly_rate = rate / (12 * 100)
    
    # Ensure tenure_months is treated as an integer for exponentiation
    tenure_months = int(tenure_months)

    if monthly_rate == 0:
        # Handle zero interest rate case: simple division of principal by tenure
        if tenure_months == 0:
            return 0 # Avoid division by zero if tenure is also zero
        emi = principal / tenure_months
    else:
        # Standard EMI formula: P * r * (1 + r)^n / ((1 + r)^n - 1)
        # Where P = Principal, r = Monthly Interest Rate, n = Tenure in Months
        try:
            numerator = principal * monthly_rate * np.power((1 + monthly_rate), tenure_months)
            denominator = np.power((1 + monthly_rate), tenure_months) - 1
            if denominator == 0: # Prevent division by zero if denominator becomes zero
                return 0 # Or handle as an error case
            emi = numerator / denominator
        except OverflowError:
            # Handle cases where np.power might result in very large numbers
            return float('inf') # Indicate that EMI is too large to calculate
            
    return round(emi, 1)




'''
import numpy as np

def emi_calc(principal, rate, tenure_months):
    monthly_rate = rate /(12*100)

    factor = np.power(1+monthly_rate * tenure_months)
    emi = (principal * monthly_rate* factor)/ (factor -1)
    return round(emi, 1)
'''