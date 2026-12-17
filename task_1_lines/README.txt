SHUMANJAH - TASK 1: STYLED LINES AND SHARED CANVAS
==================================================

FILES
-----
Project-level shared folder:
    shared/shared_canvas.py : Shared canvas, y-up coordinate conversion and pixel operations.
    shared/__init__.py      : Makes Canvas available with "from shared import Canvas".

This task folder:
    bresenham.py : Bresenham's line algorithm for all eight octants.
    test_all.py  : Automated tests, including the exact lecturer test case.
    demo.py      : Demonstration drawing eight octants and the lecturer example.

REQUIREMENTS
------------
Python 3.14
Pillow

Install Pillow:
    py -3.14 -m pip install pillow

HOW TO RUN
----------
From the project root:
    py -3.14 task_1_lines/test_all.py
    py -3.14 task_1_lines/demo.py

Or from inside the task_1_lines folder:
    py -3.14 test_all.py
    py -3.14 demo.py

COORDINATE CONVENTION
---------------------
Mathematical coordinates use y increasing upwards.
By default, the mathematical origin (0, 0) is at the bottom-left of
the image. The conversion is:
    image_x = origin_x + x
    image_y = origin_y - y

For a 500 x 500 canvas with the default origin:
    (0, 0) maps to image pixel (0, 499).

To put the origin at the centre:
    Canvas(500, 500, origin_x=250, origin_y=250)

IMPORTANT ASSIGNMENT RULE
-------------------------
The code does not call built-in line or shape drawing functions.
Bresenham calculates each pixel and Canvas.set_pixel colours it.
Pillow is used only to create the image, set/read individual pixels,
display it and save it.

LECTURER'S REQUIRED TEST
------------------------
Line from (5, 5) to (17, 12):
dx = 12
dy = 7
p0 = 2

Expected pixels:
(5,5) (6,6) (7,6) (8,7) (9,7) (10,8) (11,9)
(12,9) (13,10) (14,10) (15,11) (16,11) (17,12)

The demo prints decision parameters when verbose=True.
