"""Real outlines of the Azrieli Center (municipal building layer 513) in map metres, levels, and the plan of the mall inside. Heights: 0 = shopping level 1."""
import math
from kit import *
from terrain import T
H0 = -4.30                                   # game height of level 1: a few centimetres above the pavement at the Kaplan / Begin corner
L1, L2, L3, L4 = 0., 5.7, 11.4, 17.1         # shopping floors (three window rows of the towers each) and the roof garden
PAR = 18.35                                  # top of the wall panels
def ground(x, y): return T(x, y)+.14-H0      # pavement height in model coordinates
def road(x, y): return T(x, y)-H0
# ---- towers
RC = (508.91, 186.44); RR = 21.97; ROUND_TOP = 186.2
SQ = [(554.41, 199.18), (573.33, 166.66), (605.84, 185.61), (586.92, 218.13)]; SQ_TOP = 153.2          # counter-clockwise: west, south, east, north corner
TR = [(491.05, 114.55), (540.87, 86.06), (540.60, 143.02)]; TR_TOP = 168.3                             # counter-clockwise: west, south, north corner
ROW = 1.9                                    # height of one window row, two per floor
# ---- mall outline, walking with the outside on the right
N_ARC = [(573.04, 303.54), (569.81, 304.86), (564.53, 306.60), (559.13, 307.86), (553.63, 308.67), (548.08, 308.98), (542.54, 308.80), (537.03, 308.14), (531.59, 307.01), (526.28, 305.41), (521.20, 303.34)]
W_WALL = [(521.20, 303.34), (521.38, 204.45)]
NW_WALL = [(499.84, 166.37), (465.78, 146.51)]
CONCAVE = [(465.78, 146.51), (466.68, 144.27), (467.28, 142.29), (467.70, 140.26), (467.95, 138.19), (468.01, 136.11), (467.89, 134.03), (467.59, 131.98), (467.11, 129.95)]
CUBE = [(463.45, 132.06), (455.03, 117.32), (469.75, 108.86), (478.20, 123.60)]                        # counter-clockwise: north, west, south, east corner
SW_ARC = [(462.48, 113.04), (462.52, 112.43), (462.78, 110.35), (463.21, 108.30), (463.83, 106.29), (464.62, 104.36), (465.58, 102.49), (466.69, 100.71), (467.96, 99.04), (469.36, 97.48), (470.89, 96.05), (472.55, 94.76), (474.31, 93.63), (476.15, 92.65)]
S_WALL = [(476.15, 92.65), (502.48, 107.99)]
SE_WALL = [(540.66, 130.20), (547.63, 134.32), (580.52, 115.59)]
SE_ARC = [(580.52, 115.59), (585.80, 119.49), (590.64, 123.76), (595.09, 128.44), (598.52, 133.03), (601.00, 137.60), (602.56, 141.55), (604.36, 147.86), (605.57, 154.21), (606.21, 160.64)]
E2_WALL = [(606.21, 160.64), (584.48, 173.12)]
E_WALL = [(573.39, 210.25), (573.24, 249.96), (580.85, 254.41), (573.21, 258.79), (573.04, 303.54)]
def tower_arc(a0, a1, n): return arc(RC[0], RC[1], RR, a0, a1, n)
A_N = math.atan2(204.45-RC[1], 521.38-RC[0]); A_S = math.atan2(166.37-RC[1], 499.84-RC[0])+2*pi         # where the mall meets the round tower
PODIUM = Polygon(N_ARC+W_WALL[1:]+tower_arc(A_N, A_S, 40)[1:-1]+NW_WALL+CONCAVE[1:]+[CUBE[0], CUBE[1]]+SW_ARC+S_WALL[1:]+[TR[1], (540.66, 130.20)]+SE_WALL[1:]+SE_ARC[1:]+[(584.48, 173.12), SQ[2], SQ[3], (573.39, 210.25)]+E_WALL[1:-1])
ROOF = PODIUM.difference(unary_union([circle(*RC, RR, 64), Polygon(SQ), Polygon(TR), Polygon(CUBE)]))
# ---- inside
C0 = (547.8, 163.8); R_VOID, R_RING, R_DOME = 10.4, 18.5, 13.4
STARS_N = [(547.0, y) for y in (189.2, 207.0, 225.4, 243.6)]; STARS_S = [(523.0, 150.0), (508.4, 141.0), (493.7, 131.9)]; HALL = (547.3, 280.8); R_HALL = 16.
