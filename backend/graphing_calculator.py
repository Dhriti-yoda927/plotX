import sympy as sp
from sympy.calculus.singularities import singularities
import numpy as np


def generate_graph(exp, x_min=-20, x_max=20):
    #Declare x as a symbolic variable
    x = sp.symbols('x')

    #parse a string expression into a symbolic expression
    expression = sp.sympify(exp)

    #generate 10,000 x values between the limits 
    x_values = np.linspace(x_min, x_max, 10000)

    #covert the symbolic expression into a numerical function
    function = sp.lambdify(x, expression, modules='numpy')

    #generate all the y values for the given x 
    y_values = np.asarray(function(x_values))

    #in case x is a constant this function broadcasts the constant into 10,000 values 
    y_values = np.broadcast_to(y_values, x_values.shape).copy()

    #generate a boolean list for all the y values that are real
    valid = np.isreal(y_values) & np.isfinite(y_values)

    #store the original spacing between the x_values to figure out gaps later after filtering
    original_spacing = x_values[1] - x_values[0]

    #remove the invalid indices from x and y values
    x_values = x_values[valid]
    y_values = y_values[valid]
    y_values = y_values.real

    #Incase the no of valid x_values remaining are less than two and breakpoints aren't necessary
    if x_values.size < 2:
        if x_values.size == 1:
            return {
                "success": True,
                "data": {"x": x_values.tolist(), "y": y_values.tolist()},
                "labels": {"x": None, "y": None},
            }
        return {
            "success": True,
            "data": {"x": [], "y": []},
            "labels": {"x": None, "y": None},
        }

    #Possible points of discontinuity
    try:
        candidates = singularities(expression, x)
        discontinuities = []

        #check whether the candidates are discontinuous or not
        for point in candidates:
            left_limit = sp.limit(expression, x, point, dir='-')
            right_limit = sp.limit(expression, x, point, dir='+')

            if (
                left_limit != right_limit
                or left_limit.is_finite is not True
                or right_limit.is_finite is not True
            ):
                discontinuities.append(point)

    except Exception:
        return {
            "success": False,
            "error": "Unable to analyse this expression. Please try another expression."
        }

    #convert discontinous sympy constants into float data type
    break_points = []
    for point in discontinuities:
        if point.is_real:
            value = float(point)

            #check whether the value is finite and within the provided limits and append accordingly
            if np.isfinite(value) and x_min < value < x_max:
                break_points.append(value)

    # search the indices where the break_points would be inserted in x_values numpy array
    indices = np.searchsorted(x_values, break_points)

    #find the indices where the spacing between the x_values are abnormal indicating gaps due to removal of invalid indices
    gap_indices = np.flatnonzero(
        np.diff(x_values) > original_spacing * 1.5
    ) + 1

    #np.unique already returns the indices in a sorted manner so I can split them in the right order
    indices = np.unique(np.concatenate((indices, gap_indices)))

    #split the values by these indices to create a list of numpy arrays
    x_intervals = np.split(x_values, indices)
    y_intervals = np.split(y_values, indices)

    # convert the numpy arrays within the list to list data type
    return {
        "success": True,
        "data": {
            "x": [interval.tolist() for interval in x_intervals],
            "y": [interval.tolist() for interval in y_intervals],
        },
        "labels": {"x": None, "y": None},
    }


def generate_function(points):
    try:
        x = sp.symbols('x')
        expression = sp.interpolate(points, x)
        return {"success": True, "function": str(expression)}
    except Exception:
        return {
            "success": False,
            "error": "Unable to interpolate these points. Please check the points and try again."
        }




