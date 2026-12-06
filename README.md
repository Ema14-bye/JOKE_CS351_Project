# JOKE_CS351_Project
Shared code repository for our CS351 Final Project.

Python v.2026.10.0

Run greedy.py to read cs_courses.csv which returns a greedy 8-semester plan of available courses.


# JOKE CS351 Project: University Course Scheduling Algorithms

## Project Overview

This project explores and compares two greedy-based algorithms for generating university Computer Science course schedules: the Greedy Algorithm and the Random Priority Greedy Algorithm.

The goal is to organize required courses into semesters while accounting for scheduling constraints, including prerequisites, corequisites, course availability, credit limits, and meeting-time conflicts.

The project also evaluates the performance of both algorithms using randomly generated course catalogs of varying sizes. Their execution times and resulting semester plans are compared to examine how each algorithm performs as the number of courses increases.

## Algorithms

### 1. Greedy Algorithm

The Greedy Algorithm schedules courses based on their assigned priorities. Courses are sorted according to priority, number of dependent courses, and credit values. Higher-priority courses are considered first when constructing each semester's schedule.

The algorithm accounts for course prerequisites, corequisites, semester availability, credit limits, and meeting-time conflicts.

### 2. Random Priority Greedy Algorithm

The Random Priority Greedy Algorithm uses randomly assigned course priorities to generate different possible schedules. It repeatedly generates schedules and keeps track of the best result based on the number of semesters required and the number of courses completed.

This approach allows the algorithm to explore different scheduling possibilities and compare its results against the original Greedy Algorithm.

## Repository Contents

| File | Description |
|------|-------------|
| `greedy.py` | Implementation of the original Greedy Algorithm |
| `random_priority.py` | Implementation of the Random Priority Greedy Algorithm |
| `course_gen.py` | Generates randomized course catalogs |
| `course_gen_to_csv.py` | Exports generated course catalogs into CSV files |
| `comp_run.py` | Runs performance comparisons between the two algorithms |
| `cs_courses.csv` | Original Computer Science course catalog |
| `courses_10.csv` - `courses_200.csv` | Randomly generated course catalogs of different sizes |
| `output.csv` | Recorded results from algorithm comparison experiments |
| `greedy_time.csv` | Recorded execution-time measurements for the original Greedy Algorithm |

### Figures

The repository includes the following figures:

| Figure | Description |
|--------|-------------|
| `greedy_time_graph` | Execution-time measurements for the original Greedy Algorithm |
| `greedyrandom_time.png` | Execution-time comparison between the Greedy and Random Priority Greedy Algorithms |
| `greedyrandom_boxplots.png` | Boxplot comparison of the number of semesters required by each algorithm |
| `greedyrandom_overlaid.png` | Comparison of average semesters required as course catalog size increases |
| `semester_vs_inplan.png` | Relationship between the number of courses in a plan and the number of semesters required for each algorithm |

## Requirements

- Python 3.10 or newer

The Python implementation primarily uses standard Python libraries, including:
- `csv`
- `ast`
- `time`
- `random`

No external Python packages are required to run the scheduling algorithms themselves.

## Installation and Setup

Clone the repository:

```bash
git clone https://github.com/Ema14-bye/JOKE_CS351_Project.git
```

Navigate into the project directory:

```bash
cd JOKE_CS351_Project
```

Create a virtual environment (optional):

```bash
python -m venv venv
```

Activate the virtual environment:

**Windows:**
```bash
venv\Scripts\activate
```

**Mac/Linux:**
```bash
source venv/bin/activate
```

Since the current scheduling scripts use Python's standard library, no additional package installation is necessary.

## Running the Algorithms

### Greedy Algorithm

Run the original Greedy Algorithm:

```bash
python greedy.py
```

By default, this script reads `courses_50.csv` and generates an eight-or-more-semester course plan, depending on the catalog and scheduling constraints.

### Random Priority Greedy Algorithm

Run the Random Priority Greedy Algorithm:

```bash
python random_priority.py
```

By default, this script reads `courses_200.csv` and generates a schedule using randomized course priorities.

### Generating Course Catalogs

To generate a randomized course catalog, run:

```bash
python course_gen_to_csv.py
```

By default, this generates a catalog containing 100 courses and saves it as `courses_100.csv`.

The `save_courses_to_csv()` function in `course_gen_to_csv.py` can also be called with different course counts and output filenames.

### Comparing Algorithm Performance

The `comp_run.py` script is designed to run repeated performance comparisons between the two algorithms.

It generates randomized course catalogs ranging from 50 to 800 courses, runs both algorithms on each catalog, and records their execution times and resulting semester counts in `output.csv`.

**Note:** The comparison script requires its missing `new_greedy.py` dependency to be restored or its import corrected before it can run successfully.

## Results and Figures

The following figures illustrate the performance and scheduling results of the two algorithms.

### Greedy Algorithm Execution Time

![Greedy Algorithm Execution Time](greedy_time_graph)

This figure displays execution-time measurements for the original Greedy Algorithm across different course catalog sizes.

### Greedy vs. Random Priority Greedy: Execution Time

![Execution Time Comparison](greedyrandom_time.png)

This figure compares the execution times of both algorithms as the number of courses increases.

### Greedy vs. Random Priority Greedy: Semester Comparison

![Semester Comparison Boxplots](greedyrandom_boxplots.png)

These boxplots compare the distribution of the number of semesters required by each algorithm across different course catalog sizes.

### Average Semesters vs. Number of Courses

![Average Semesters Comparison](greedyrandom_overlaid.png)

This figure compares the average number of semesters required by both algorithms as the number of courses increases.

### Number of Semesters vs. Courses in Plan

![Semester vs. Courses in Plan](semester_vs_inplan.png)

This figure illustrates the relationship between the number of courses included in a plan and the number of semesters required by each algorithm.

## Notes on Reproducibility

The repository includes the CSV datasets, recorded experimental results, and PNG figures used in the project.

The existing Python scripts reproduce course scheduling and randomized catalog generation. However, the original plotting scripts used to create the included figures are not currently included in the repository.

The comparison script also requires its missing `new_greedy.py` dependency to be addressed before the performance experiment can be rerun from a clean clone.

## References

[Add relevant research papers, articles, and other sources used in the project.]
