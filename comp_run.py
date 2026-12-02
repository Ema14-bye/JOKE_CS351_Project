import random_priority
import new_greedy
import csv
import time
import course_gen

FIELDNAMES = ["algo", "sem", "time", "size"]


if __name__ == "__main__":
    with open("output.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        for i in range(10):
            for t in [50, 100, 150, 200, 250, 300, 350, 400, 450, 500, 550, 600, 650, 700, 750, 800]:
                catalog = course_gen.course_gen(t)
                start = time.perf_counter()
                plan, completed = new_greedy.greedy_schedule(catalog, (3*t), 18)
                end = time.perf_counter()
                print("Execution time:", end - start, "seconds")
                print("Size:", t)
                print("Semesters:", len(plan))
                writer.writerow({"algo":"greedy", "sem":len(plan), "time":end-start, "size":t})
                start = time.perf_counter()
                plan, completed = random_priority.rand_greedy_schedule(catalog, (3*t), 18)
                end = time.perf_counter()
                print("Execution time:", end - start, "seconds")
                print("Size:", t)
                print("Semesters:", len(plan))
                writer.writerow({"algo":"random", "sem":len(plan), "time":end-start, "size":t})
