# ENG 1112 Project 4 Pipeline, Felix Le, 222688261
# 1. Paste your own rotation, dot_product and apply from Project 3 over the three placeholders.
# 2. Write the eleven functions marked "replace", in the order of the guide (Parts B to D).
# 3. Write the numbered steps in the main code at the bottom.
# Test every function on the sample files scan_A.csv and scan_B.csv before you use your own scans.

import math
import matplotlib.pyplot as plt  # installed once with: pip install matplotlib pyserial
from linsolve import solve  # the Project 2 solver, see Part C of the guide

SHIFT_X = 50.0          # how far the scanner moved from position A to position B, in cm,
SHIFT_Y = 0.0           # measured with the tape: x to the scanner's right, y straight ahead
WINDOW_LOW = 60.0       # the wall fit uses the readings between these two servo angles,
WINDOW_HIGH = 120.0     # in degrees
MINIMUM_STRENGTH = 100  # a reading with a weaker signal than this is thrown away


# The three functions you wrote in Project 3. Paste your own over these.

def rotation(angle_in_degrees):
    # In: angle (degrees). Out: unitless 2-by-2 rotation matrix.
    angle_in_radians = math.radians(angle_in_degrees)
    c = math.cos(angle_in_radians)
    s = math.sin(angle_in_radians)
    return [[c, -s], [s, c]]
# def rotation(angle_in_degrees):
#     # An angle in degrees goes in. Returns the 2 by 2 rotation matrix [[cos, -sin], [sin, cos]]
#     # as a list of two lists. Its entries have no units.
#     return [[1.0, 0.0], [0.0, 1.0]]  # replace this line


# def dot_product(vector_1, vector_2):
#     # Two vectors of equal size go in, one number comes out: the sum of the products of the
#     # matching entries.
#     return 0.0  # replace this line


def dot_product(vector_1, vector_2):
    # In: 2 equal-size number lists. Out: one number (same units squared).
    total = 0.0
    for index in range(len(vector_1)):
        total += vector_1[index] * vector_2[index]
    return total


# def apply(matrix, vector):
#     # A matrix times a vector of compatible size. Returns a list with one number for each row,
#     # the dot product of that row with the vector.
#     return [0.0, 0.0]  # replace this line

def apply(matrix, vector):
    # In: unitless matrix and compatible vector. Out: vector (same units as input).
    result = []
    for row in matrix:
        result.append(dot_product(row, vector))
    return result

# The eleven functions of Project 4. A polar point is [angle, distance] and an xy point is [x, y].

def polar_to_xy(polar_points):
    # A list of polar points [angle, distance] goes in, the angle in degrees and the distance in
    # cm. A list of xy points [x, y] in cm comes out, one for each polar point: the vector
    # [distance, 0] rotated by the angle, with your own rotation and apply.
    xy_points = []
    for angle, distance in polar_points:
        xy_points.append(apply(rotation(angle), [distance, 0.0]))
    return xy_points


def wall_segment(polar_points, low_angle, high_angle):
    # A list of polar points [angle, distance] and two angles in degrees go in. The segment of
    # the sweep from low_angle to high_angle comes out: the polar points whose angle is from
    # low_angle to high_angle, both included, in the same order.
    return [point[:] for point in polar_points
            if low_angle <= point[0] <= high_angle]


def normal_equations(xy_points):
    # A list of xy points [x, y] in cm goes in. The augmented matrix of the 2 by 2 normal
    # equations of the least squares line y = slope * x + intercept comes out:
    # [[sum of x*x, sum of x, sum of x*y], [sum of x, number of points, sum of y]].
    # Add up the four sums with one loop.
    sum_xx = 0.0
    sum_x = 0.0
    sum_xy = 0.0
    sum_y = 0.0
    number = len(xy_points)
    for x, y in xy_points:
        sum_xx += x * x
        sum_x += x
        sum_xy += x * y
        sum_y += y
    return [[sum_xx, sum_x, sum_xy], [sum_x, float(number), sum_y]]


def fit_line(xy_points):
    # A list of xy points [x, y] in cm goes in. The slope (no units) and the intercept (in cm) of
    # the least squares line y = slope * x + intercept come out. Call normal_equations, then
    # solve the system with solve().
    solution = solve(2, normal_equations(xy_points))
    if solution is None:
        raise ValueError("The wall points do not define a unique line")
    slope = solution[0]
    intercept = solution[1]
    return slope, intercept


def twist(slope_a, slope_b):
    # The slope of the wall line in scan A and its slope in scan B go in. The angle between the
    # two lines comes out, in degrees: arctan(slope_a) - arctan(slope_b), converted with
    # math.degrees.
    return math.degrees(math.atan(slope_a) - math.atan(slope_b))


def rotate_polar_points(polar_points, delta_angle):
    # A list of polar points [angle, distance] and an angle in degrees go in. Every polar point
    # is rotated about the scanner by delta_angle: delta_angle is added to its angle and its
    # distance stays as it is. The list of rotated polar points comes out.
    return [[point[0] + delta_angle, point[1]] for point in polar_points]


def shift_xy_points(xy_points, delta_x, delta_y):
    # A list of xy points [x, y] in cm and a shift in cm go in. delta_x is added to every x and
    # delta_y to every y. The list of shifted xy points comes out.
    return [[point[0] + delta_x, point[1] + delta_y] for point in xy_points]


def covariance(xy_points):
    # A list of xy points [x, y] in cm goes in. Two things come out: the covariance matrix
    # [[c_xx, c_xy], [c_xy, c_yy]] in square cm, and the centre [mean x, mean y] in cm.
    # One loop for the two means, a second loop for the three sums, then divide by n - 1.
    number = len(xy_points)
    if number < 2:
        raise ValueError("Covariance requires at least two points")

    mean_x = 0.0
    mean_y = 0.0
    for x, y in xy_points:
        mean_x += x
        mean_y += y
    mean_x /= number
    mean_y /= number
    centre = [mean_x, mean_y]

    sum_xx = 0.0
    sum_xy = 0.0
    sum_yy = 0.0
    for x, y in xy_points:
        dx = x - mean_x
        dy = y - mean_y
        sum_xx += dx * dx
        sum_xy += dx * dy
        sum_yy += dy * dy
    matrix = [[sum_xx / (number - 1), sum_xy / (number - 1)],
              [sum_xy / (number - 1), sum_yy / (number - 1)]]
    return matrix, centre


def eig2(matrix):
    # A symmetric 2 by 2 matrix [[c_xx, c_xy], [c_xy, c_yy]] goes in. Three things come out:
    # the larger eigenvalue, the smaller eigenvalue, and the unit eigenvector [v_x, v_y] of the
    # larger one. Trace, determinant, quadratic formula, one row of (C - eigenvalue * I) v = 0,
    # then divide the vector by its length. No library call in this function.
    c_xx = matrix[0][0]
    c_xy = matrix[0][1]
    c_yy = matrix[1][1]
    trace = c_xx + c_yy
    determinant = c_xx * c_yy - c_xy * c_xy
    discriminant = math.sqrt(max(trace * trace - 4.0 * determinant, 0.0))
    eigenvalue_1 = (trace + discriminant) / 2.0
    eigenvalue_2 = (trace - discriminant) / 2.0

    if abs(c_xy) > 1e-12:
        eigenvector_1 = [c_xy, eigenvalue_1 - c_xx]
    elif c_xx >= c_yy:
        eigenvector_1 = [1.0, 0.0]
    else:
        eigenvector_1 = [0.0, 1.0]
    length = math.sqrt(eigenvector_1[0] ** 2 + eigenvector_1[1] ** 2)
    if length == 0.0:
        eigenvector_1 = [1.0, 0.0]
    else:
        eigenvector_1 = [eigenvector_1[0] / length,
                         eigenvector_1[1] / length]
    return eigenvalue_1, eigenvalue_2, eigenvector_1


def heading(eigenvector):
    # A vector [v_x, v_y] goes in. The angle of its line above the x axis comes out, in degrees,
    # more than -90 and at most 90. The vectors v and -v lie on the same line, so they must give
    # the same heading: math.atan2 first, then add or subtract 180 when the angle is out of range.
    heading_in_degrees = math.degrees(math.atan2(eigenvector[1],
                                                  eigenvector[0]))
    while heading_in_degrees <= -90.0:
        heading_in_degrees += 180.0
    while heading_in_degrees > 90.0:
        heading_in_degrees -= 180.0
    return heading_in_degrees


def orient(xy_points, centre, heading_in_degrees):
    # A list of xy points [x, y] in cm, the centre of the cloud and its heading in degrees go in.
    # Subtract the centre from every point with your shift_xy_points, then rotate every point by
    # minus the heading with your rotation and apply, so that the long direction lies along the
    # x axis. The list of new xy points comes out.
    centred = shift_xy_points(xy_points, -centre[0], -centre[1])
    rotation_matrix = rotation(-heading_in_degrees)
    return [apply(rotation_matrix, point) for point in centred]


# The five functions below are supplied. Read them. You may change them, and you do not have to.

def read_scan(file_name):
    # Reads a sweep saved by p4_capture.py. Returns a list of polar points [angle, distance],
    # one for each reading that is kept: the angle in degrees and the distance in cm. A reading
    # is kept only when its distance is positive and its signal strength is at least
    # MINIMUM_STRENGTH.
    polar_points = []
    source = open(file_name)
    source.readline()  # the first line is the header, skip it
    for line in source:
        parts = line.strip().split(",")
        if len(parts) == 3:
            angle = float(parts[0])
            distance = float(parts[1])
            strength = float(parts[2])
            if distance > 0 and strength >= MINIMUM_STRENGTH:
                polar_points += [[angle, distance]]
    source.close()
    return polar_points


def read_xy(file_name):
    # Reads a file of points with the header x,y. Returns a list of xy points [x, y] in cm.
    xy_points = []
    source = open(file_name)
    source.readline()  # the first line is the header, skip it
    for line in source:
        parts = line.strip().split(",")
        if len(parts) == 2:
            xy_points += [[float(parts[0]), float(parts[1])]]
    source.close()
    return xy_points


def save_xy(file_name, xy_points):
    # Saves a list of xy points [x, y] as a file with the header x,y, two decimals for each number.
    target = open(file_name, "w")
    target.write("x,y\n")
    for xy_point in xy_points:
        target.write(str(round(xy_point[0], 2)) + "," + str(round(xy_point[1], 2)) + "\n")
    target.close()
    print("saved", file_name)


def plot_map(clouds, labels, title, file_name):
    # Draws one or more clouds of points in one picture, with the same scale on both axes, and
    # saves it. clouds is a list of clouds, each cloud a list of xy points [x, y] in cm, and labels
    # has one name for each cloud. Example: plot_map([xy_points_a], ["scan A"], "One sweep", "p4_sweep.png")
    figure, axes = plt.subplots(figsize=(7, 5))
    for k in range(len(clouds)):
        xs = []
        ys = []
        for point in clouds[k]:
            xs += [point[0]]
            ys += [point[1]]
        axes.scatter(xs, ys, s=8, label=labels[k])
    axes.set_aspect("equal")  # one cm is the same length on both axes, so a square room looks square
    axes.set_xlabel("x (cm)")
    axes.set_ylabel("y (cm)")
    axes.set_title(title)
    axes.grid(True, linewidth=0.3)
    axes.legend(loc="upper left", bbox_to_anchor=(1.02, 1.0))  # the legend sits beside the picture
    figure.savefig(file_name, dpi=150, bbox_inches="tight")
    plt.close(figure)
    print("saved", file_name)


def plot_axes(xy_points, centre, eigenvalue_1, eigenvalue_2, eigenvector_1, title, file_name):
    # Draws one cloud with its two principal directions through the centre and saves it. Each
    # direction is drawn two standard deviations long each way, and a standard deviation is the
    # square root of the eigenvalue.
    figure, axes = plt.subplots(figsize=(7, 5))
    xs = []
    ys = []
    for xy_point in xy_points:
        xs += [xy_point[0]]
        ys += [xy_point[1]]
    axes.scatter(xs, ys, s=8, color="0.6", label="points")
    eigenvector_2 = [-eigenvector_1[1], eigenvector_1[0]]  # at a right angle to the first
    half_1 = 2.0 * math.sqrt(eigenvalue_1)
    half_2 = 2.0 * math.sqrt(max(eigenvalue_2, 0.0))
    axes.plot([centre[0] - half_1 * eigenvector_1[0], centre[0] + half_1 * eigenvector_1[0]],
              [centre[1] - half_1 * eigenvector_1[1], centre[1] + half_1 * eigenvector_1[1]],
              color="red", linewidth=2, label="first direction")
    axes.plot([centre[0] - half_2 * eigenvector_2[0], centre[0] + half_2 * eigenvector_2[0]],
              [centre[1] - half_2 * eigenvector_2[1], centre[1] + half_2 * eigenvector_2[1]],
              color="navy", linewidth=2, label="second direction")
    axes.set_aspect("equal")
    axes.set_xlabel("x (cm)")
    axes.set_ylabel("y (cm)")
    axes.set_title(title)
    axes.grid(True, linewidth=0.3)
    axes.legend(loc="upper left", bbox_to_anchor=(1.02, 1.0))  # the legend sits beside the picture
    figure.savefig(file_name, dpi=150, bbox_inches="tight")
    plt.close(figure)
    print("saved", file_name)


# here the main code starts
print("First scan file: ", end="")
name_a = input()
print("Second scan file, or Enter if there is none yet: ", end="")
name_b = input()
print("Corridor file, or Enter to leave it out: ", end="")
name_corridor = input()

polar_points_a = read_scan(name_a)
print("Scan A:", len(polar_points_a), "readings kept")
# Part B
# 1. convert polar_points_a to xy points with polar_to_xy and draw them with plot_map as
#    p4_sweep.png
xy_points_a = polar_to_xy(polar_points_a)
plot_map([xy_points_a], ["scan A"], "One sweep", "p4_sweep.png")

if name_b != "":
    polar_points_b = read_scan(name_b)
    print("Scan B:", len(polar_points_b), "readings kept")
    # Part C
    # 2. fit the wall in each scan: wall_segment with WINDOW_LOW and WINDOW_HIGH, then polar_to_xy,
    #    then fit_line. Print the two slopes and the two intercepts.
    wall_a = wall_segment(polar_points_a, WINDOW_LOW, WINDOW_HIGH)
    wall_b = wall_segment(polar_points_b, WINDOW_LOW, WINDOW_HIGH)
    slope_a, intercept_a = fit_line(polar_to_xy(wall_a))
    slope_b, intercept_b = fit_line(polar_to_xy(wall_b))
    print("Scan A wall: slope =", slope_a, "intercept =", intercept_a)
    print("Scan B wall: slope =", slope_b, "intercept =", intercept_b)
    # 3. work out the twist in degrees with twist and print it
    twist_degrees = twist(slope_a, slope_b)
    print("Twist:", twist_degrees, "degrees")
    # 4. move scan B onto scan A: rotate_polar_points with the twist, then polar_to_xy, then
    #    shift_xy_points with SHIFT_X and SHIFT_Y. Join the result to the xy points of scan A,
    #    save the merged points as merged.csv and draw the two scans in one picture with plot_map
    #    as p4_merged.png
    xy_points_b = polar_to_xy(rotate_polar_points(polar_points_b, twist_degrees))
    xy_points_b = shift_xy_points(xy_points_b, SHIFT_X, SHIFT_Y)
    merged = xy_points_a + xy_points_b
    save_xy("merged.csv", merged)
    plot_map([xy_points_a, xy_points_b], ["scan A", "scan B"],
             "Merged sweeps", "p4_merged.png")
    # Part D
    # 5. covariance of the merged points, then eig2 and heading. Print the centre, the three
    #    covariance numbers, the two eigenvalues, their ratio, the eigenvector and the heading.
    covariance_matrix, centre = covariance(merged)
    eigenvalue_1, eigenvalue_2, eigenvector_1 = eig2(covariance_matrix)
    heading_in_degrees = heading(eigenvector_1)
    eigenvalue_ratio = eigenvalue_1 / eigenvalue_2 if eigenvalue_2 != 0.0 else float("inf")
    print("Centre:", centre)
    print("Covariance: c_xx =", covariance_matrix[0][0],
          "c_xy =", covariance_matrix[0][1],
          "c_yy =", covariance_matrix[1][1])
    print("Eigenvalues:", eigenvalue_1, eigenvalue_2)
    print("Eigenvalue ratio:", eigenvalue_ratio)
    print("Eigenvector:", eigenvector_1)
    print("Heading:", heading_in_degrees, "degrees")
    # 6. draw the merged points and their principal directions with plot_axes as p4_directions.png,
    #    then orient the merged points, save them as oriented.csv and draw them as p4_oriented.png
    plot_axes(merged, centre, eigenvalue_1, eigenvalue_2, eigenvector_1,
              "Merged principal directions", "p4_directions.png")
    oriented = orient(merged, centre, heading_in_degrees)
    save_xy("oriented.csv", oriented)
    plot_map([oriented], ["oriented"], "Oriented cloud", "p4_oriented.png")

if name_corridor != "":
    corridor = read_xy(name_corridor)
    print("Corridor:", len(corridor), "points")
    # Part E
    # 7. steps 5 and 6 again for the corridor, saved as p4_corridor.png, corridor_oriented.csv
    #    and p4_corridor_oriented.png
    corridor_matrix, corridor_centre = covariance(corridor)
    corridor_eigenvalue_1, corridor_eigenvalue_2, corridor_eigenvector_1 = eig2(corridor_matrix)
    corridor_heading = heading(corridor_eigenvector_1)
    print("Corridor centre:", corridor_centre)
    print("Corridor covariance:", corridor_matrix)
    print("Corridor eigenvalues:", corridor_eigenvalue_1, corridor_eigenvalue_2)
    print("Corridor eigenvector:", corridor_eigenvector_1)
    print("Corridor heading:", corridor_heading, "degrees")
    plot_axes(corridor, corridor_centre,
              corridor_eigenvalue_1, corridor_eigenvalue_2, corridor_eigenvector_1,
              "Corridor principal directions", "p4_corridor.png")
    corridor_oriented = orient(corridor, corridor_centre, corridor_heading)
    save_xy("corridor_oriented.csv", corridor_oriented)
    plot_map([corridor_oriented], ["corridor"],
             "Oriented corridor", "p4_corridor_oriented.png")
    # 8. the check (see Part E of the guide): the matrix times your eigenvector, found with your
    #    own apply, must equal the eigenvalue times the eigenvector. Print both pairs.
    product = apply(corridor_matrix, corridor_eigenvector_1)
    scaled = [corridor_eigenvalue_1 * value for value in corridor_eigenvector_1]
    print("Corridor eigencheck matrix*vector =", product)
    print("Corridor eigencheck lambda*vector =", scaled)
