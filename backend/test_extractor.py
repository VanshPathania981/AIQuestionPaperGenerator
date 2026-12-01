from app.topic_extraction.extractor import extract_topics

sample_syllabus = """
UNIT 1: INTRODUCTION TO COMPUTER SCIENCE

1.1 Introduction to Computers
1.2 Characteristics of Computers
1.3 Applications of Computers

UNIT 2: DATA STRUCTURES

2.1 Arrays
2.2 Linked Lists
2.3 Stacks and Queues

UNIT 3: DATABASE MANAGEMENT

3.1 Introduction to DBMS
3.2 Database Models
3.3 SQL Basics
"""

result = extract_topics(sample_syllabus)

for unit in result:
    print("\nUNIT:", unit["title"])

    for topic in unit["topics"]:
        print("  Topic:", topic["title"])

        for subtopic in topic["subtopics"]:
            print("    Subtopic:", subtopic)
