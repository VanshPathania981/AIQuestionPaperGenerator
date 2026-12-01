
import re


def clean_line(line: str) -> str:
    """Remove extra spaces and common bullet characters."""
    line = re.sub(r"^[\s•●▪\-*]+", "", line)
    return line.strip()


def extract_topics(syllabus_text: str):
    """
    Extract units, topics and subtopics from syllabus text.
    This is a first-version rule-based extractor.
    """

    units = []
    current_unit = None
    current_topic = None

    lines = syllabus_text.splitlines()

    unit_pattern = re.compile(
        r"^(?:UNIT|MODULE|CHAPTER)\s*[-:]?\s*"
        r"([IVXLCDM]+|\d+)\s*[:.\-]?\s*(.*)$",
        re.IGNORECASE
    )

    topic_pattern = re.compile(
        r"^(?:\d+(?:\.\d+)+|[A-Z]\.\d+)[.)]?\s+(.+)$"
    )

    for raw_line in lines:
        line = clean_line(raw_line)

        if not line or len(line) < 3:
            continue

        unit_match = unit_pattern.match(line)

        if unit_match:
            unit_number = unit_match.group(1)
            unit_title = unit_match.group(2).strip()

            current_unit = {
                "unit_number": unit_number,
                "title": unit_title or f"Unit {unit_number}",
                "topics": []
            }

            units.append(current_unit)
            current_topic = None
            continue

        if current_unit is None:
            continue

        topic_match = topic_pattern.match(line)

        if topic_match:
            topic_title = topic_match.group(1).strip()

            current_topic = {
                "title": topic_title,
                "subtopics": []
            }

            current_unit["topics"].append(current_topic)
            continue

        # Treat ordinary lines as topic headings or subtopics.
        if current_topic is None:
            current_topic = {
                "title": line,
                "subtopics": []
            }
            current_unit["topics"].append(current_topic)
        else:
            current_topic["subtopics"].append(line)

    return units
