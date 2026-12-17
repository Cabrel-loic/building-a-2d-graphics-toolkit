# COME5101 — Building a 2D Graphics Toolkit

**The University of Bamenda**  
**National Higher Polytechnic Institute (NAHPI)**  
Department of Computer Engineering

| Project Information | Details |
|---|---|
| Course | COME5101 – Computer Graphics Systems |
| Academic Year | 2026/2027 |
| Level | 500 (Year 4) |
| Group | Group 8 |
| Total Marks | 30 Marks |

---

## Repository Structure

Each task has its own folder. Common code lives in `shared/`.

```text
shared/
    shared_canvas.py     Shared Canvas used by every task
task_1_lines/
    bresenham.py         Bresenham line algorithm
task_2_ellipses/
    midpoint_ellipse.py  Midpoint ellipse and circle algorithm
    output/              Generated images and test logs
```

Add each new task as its own folder, for example `task_3_filling/`,
`task_4_transformations/`, `task_5_clipping/`, and `task_6_plotting/`.
All tasks import the shared canvas with:

```python
from shared import Canvas
```

---

## 1. Project Overview

This project involves the development of a small two-dimensional (2D) graphics toolkit from first principles. The objective is to implement fundamental computer graphics algorithms by manually controlling individual pixels rather than relying on built-in drawing operations provided by graphics libraries.

The toolkit will provide the essential functionalities required to draw styled lines, generate ellipses, fill polygons using different filling rules and patterns, perform geometric transformations, and implement clipping operations with multiple viewports.

The developed graphics toolkit will subsequently be used to build a data-plotting application capable of reading data from a file and generating bar charts and line graphs using the implemented graphics algorithms.

The project covers major concepts from Chapters 4–6 of the COME5101 Computer Graphics Systems course.

## 2. Project Objectives

The main objectives of this project are to:

- Understand and implement fundamental 2D computer graphics algorithms.
- Develop graphics operations from first principles through individual pixel manipulation.
- Implement geometric transformations using homogeneous coordinates and matrix operations.
- Understand polygon filling techniques, including different filling rules and patterns.
- Apply line, polygon and point clipping algorithms.
- Implement window-to-viewport transformations and multiple viewports.
- Integrate the developed algorithms into a functional data-plotting application.
- Demonstrate the practical application of computer graphics concepts through working programs, test cases and visual outputs.

## 3. Project Tasks and Expected Functionalities

The project is divided into six major tasks.

### Task 1: Styled Lines (5 Marks)

This task focuses on implementing line-drawing algorithms and different line styles.

Expected functionalities:

- Develop a shared canvas module with a `set_pixel(x, y, colour)` function.
- Implement Bresenham's line-drawing algorithm for all eight octants using integer arithmetic.
- Support dashed and dotted lines controlled by repeating bit patterns.
- Implement thick lines of a specified pixel width.
- Generate a 20 × 20 graph-paper grid using dotted lines and solid, 3-pixel-thick coordinate axes.
- Verify the implementation against the lecturer's specified test case and print the decision parameters.

### Task 2: Ellipses (4 Marks)

This task focuses on implementing the midpoint ellipse-drawing algorithm.

Expected functionalities:

- Implement the midpoint ellipse algorithm using its two regions.
- Support four-way symmetry when plotting ellipse pixels.
- Demonstrate that the ellipse algorithm correctly draws circles when both radii are equal.
- Generate an atom illustration consisting of three ellipses rotated by 0°, 60° and 120° around a common centre.
- Draw a filled circle representing the nucleus.
- Use the transformation matrices developed in Task 4 to rotate the plotted ellipse points.
- Verify the implementation against the lecturer's specified ellipse test case.

### Task 3: Polygon Filling with Rules and Patterns (6 Marks)

This task focuses on filling polygonal regions using different algorithms, rules and patterns.

Expected functionalities:

- Implement scan-line polygon filling using an Edge Table (ET) and Active Edge Table (AET).
- Support both the even–odd and non-zero winding filling rules.
- Implement solid-colour, checkerboard and diagonal-hatching fill patterns.
- Determine pattern colours using pixel coordinates.
- Implement a non-recursive, span-based seed filling algorithm that fills horizontal runs and stores seeds for runs above and below.
- Demonstrate the differences between the even–odd and non-zero filling rules using the lecturer's specified five-pointed star test case.

### Task 4: Transformations and Hierarchy (5 Marks)

This task focuses on implementing geometric transformations using homogeneous coordinate matrices and demonstrating hierarchical transformations.

Expected functionalities:

- Develop a matrix module using 3 × 3 homogeneous transformation matrices.
- Implement translation, rotation, scaling and shearing.
- Implement matrix multiplication and matrix inversion.
- Support inversion of composite transformations by reversing the order of the individual inverses.
- Implement the application of transformation matrices to 2D points.
- Develop a `reflect_about_line(m, c)` function for reflecting points about an arbitrary line defined by y = mx + c.
- Follow the composite transformation specified in the assignment and verify the implementation using the lecturer's mandatory reflection test case.
- Produce a solar-system animation containing at least 36 frames, consisting of a central sun, a planet orbiting the sun and a moon orbiting the planet.
- Use hierarchical transformations to calculate the positions of the celestial objects.
- Draw the solar-system objects using the group's own ellipse and filling functions.

### Task 5: Clipping and Viewports (6 Marks)

This task focuses on implementing clipping algorithms and displaying graphical scenes through multiple viewports.

Expected functionalities:

- Implement the Cohen–Sutherland line-clipping algorithm.
- Implement the Sutherland–Hodgman polygon-clipping algorithm.
- Implement point clipping for markers.
- Implement window-to-viewport coordinate transformation.
- Display the same graphical scene in two side-by-side viewports:
  - An overview showing the entire scene.
  - A zoomed viewport showing a selected region.
- Allow the user to move the zoomed window using the keyboard arrow keys.
- Print region codes and intermediate polygon results to make the clipping operations verifiable.
- Validate the implementation using the lecturer's specified clipping test cases.

### Task 6: Data-Plotting Program, Report and Demonstration (4 Marks)

This task integrates the developed graphics toolkit into a functional data-plotting application.

Expected functionalities:

- Read a small dataset from an external data file, such as monthly rainfall data for Bamenda.
- Draw coordinate axes with tick marks.
- Generate a bar chart using pattern-filled bars.
- Generate a line graph representing the same dataset using dashed lines and point markers.
- Include a legend box identifying the plotted data.
- Map the dataset coordinates to the plotting area using the window-to-viewport transformation.
- Clip all chart elements to the plotting area.
- Save the generated chart as an image.
- Prepare the final technical report and conduct a 10-minute project demonstration.

## 4. Technical Requirements and Implementation Rules

The following rules govern the development of the entire project:

**Programming Language**

Python 3 is the recommended implementation language. C, C++, Java and JavaScript (HTML Canvas) are also accepted. However, the entire project must use one programming language consistently.

**Pixel-Based Drawing**

All drawing algorithms must be implemented by the group through individual pixel manipulation.

A graphics library may only be used to:
- Create a blank image or pixel array.
- Set individual pixels.
- Display or save generated images.

Built-in drawing, filling, transformation and clipping operations are not permitted.

Examples of prohibited operations include:
- PIL ImageDraw drawing functions.
- HTML Canvas `lineTo()` and `fill()`.
- OpenCV drawing operations.
- Matplotlib functions for directly plotting the charts.

**Coordinate Convention**

All pixels must use integer coordinates, with the y-coordinate increasing upwards, following the convention in the course notes.

**Original Implementation**

All source code must be written by the group. Copying code from another group is prohibited. Submitting AI-generated code that members cannot explain will attract penalties. Any group member may be asked to explain any part of the implementation.

## 5. Testing and Verification

Every algorithm implemented in the project must be accompanied by:

1. Pseudocode describing its operation.
2. A working program implementing the algorithm.
3. Test cases demonstrating its correctness against the expected results specified in the assignment.

The project will use the lecturer's supplied test cases as the primary verification criteria.

Test outputs, intermediate calculations and generated images should be retained as evidence of successful implementation.

## 6. Project Collaboration and Responsibilities

The project is developed collaboratively by ten group members, with responsibilities distributed across the six assigned tasks.

Each member is expected to:

- Contribute actively to the implementation of their assigned task.
- Write the corresponding section of the technical report.
- Prepare and execute relevant test cases.
- Review the code of at least one other task.
- Maintain and document their contributions.
- Understand their implementation and be prepared to explain it during the project demonstration.

GitHub will be used as the central platform for source-code management, collaboration, version control and integration.

Development should follow a structured branching and pull-request workflow to maintain code quality and prevent conflicts during integration.

## 7. Final Deliverables

The group is expected to submit one ZIP archive named:

`COME5101_GroupN.zip`

The submission must contain:

- Source code organized by task.
- A README explaining the project and how to run each program.
- Generated output images.
- Solar-system animation frames.
- The final technical report in PDF format.

The technical report must not exceed 15 pages and must include:

- Pseudocode for the implemented algorithms.
- Explanations of the algorithms and their implementations.
- Screenshots of the program outputs.
- Test cases and their results for each task.
- A contribution table signed by all group members.

## 8. Project Demonstration

The group will conduct a 10-minute demonstration of the completed project.

Members will be selected randomly to explain different parts of the implementation. Therefore, every member must understand the algorithms, implementation decisions and results of the project.

The demonstration is part of the final assessment.

## 9. Assessment and Mark Distribution

The project contributes 30 marks to the overall course assessment.

| Task | Description | Marks |
|---|---|---:|
| Task 1 | Styled Lines | 5 |
| Task 2 | Ellipses | 4 |
| Task 3 | Polygon Filling | 6 |
| Task 4 | Transformations and Hierarchy | 5 |
| Task 5 | Clipping and Viewports | 6 |
| Task 6 | Plotting Program, Report and Demonstration | 4 |
| **Total** | | **30** |

Assessment considers the correctness of algorithms and implementations, test results, generated outputs, technical explanations, report quality and demonstration performance.

Individual marks may be reduced based on contribution records, confidential peer assessments and performance during the demonstration.

## 10. Conclusion

The project aims to transform theoretical knowledge of computer graphics into a practical, integrated software toolkit. By implementing the fundamental graphics algorithms from first principles and combining them into a data-plotting application, the group will demonstrate its understanding of 2D graphics operations, geometric transformations, filling techniques, clipping and graphical visualization.

The final outcome should be a functional, tested and well-documented 2D graphics toolkit accompanied by a working data-plotting application and the required academic deliverables.