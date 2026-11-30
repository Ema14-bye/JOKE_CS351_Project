import random

"""
gen_prerecs(val_to):

generates a list of random length between 0 and val_to
of random unique numbers between 0 and val_to
"""
def gen_prerecs(val_to: int):
    if val_to <= 0:
        return []
    l_out = []
    num = int(random.triangular(0, val_to, 0))
    for _ in range(num):
        req = [str(random.randint(0, val_to - 1))]
        while req in l_out:
            req = [str(random.randint(0, val_to - 1))]
        l_out.append(req)
    return l_out
"""
gen_meet():

eensy teensy helper to get a random combination of common
class days and common class times
"""
def gen_meet():
    return random.choice(["MWF", "MW", "TTh"]) + " " + random.choice(["8:00-9:00", "8:00-11:00", "8:40-10:10", "9:10-10:10", "10:20-11:20", "10:20-11:50", "12:00-13:00", "13:10-14:40", "13:10-16:10", "13:10-14:10", "13:10-15:10", "14:50-16:20"])

"""
course_gen(size):

generates a dictionary where every integer
from 0 to size is a key and represents a 
course. each dictionary entry contains
another dictionary, containing the id,
credits, prerequisites, corequisites, terms 
offered, frequency of the course being 
offered, meeting time, priority, and 
dependents (in that order).

currently, for the sake of coding this fast,
the function does not generate values for
-corequisites
-frequency of offering

"""


def course_gen(size):
    courses = {}
    for i in range(size):
        courses[str(i)] = {
            "id": str(i),
            "credits": int(random.triangular(1, 5, 4)),
            "prerequisites": gen_prerecs(i),
            "corequisites": [],
            "terms": random.choice([["Fall", "Spring"], ["Fall"], ["Spring"]]),
            "offered": "annual",
            "meeting_times": [gen_meet()],
            "priority": int(random.triangular(1, 3, 1)),
            "dependents": [],
        }
        for prereq_group in courses[str(i)]["prerequisites"]:
            for prereq_id in prereq_group:
                if str(i) not in courses[prereq_id]["dependents"]:
                    courses[prereq_id]["dependents"].append(str(i))

    return courses