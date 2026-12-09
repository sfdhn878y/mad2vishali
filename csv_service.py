import csv
import os
import tempfile
from pathlib import Path


# Export Directory

EXPORT_DIRECTORY = (
    Path(__file__).resolve().parent / 'exports'
)


# CSV Column Names

CSV_HEADERS = [

    'Student ID',
    'Exam Name',
    'Course',
    'Exam Date',
    'Examiner',
    'Marks',
    'Status'

]


# Prevent CSV Formula Injection

def sanitize_csv_value(value):

    if value is None:
        return ''

    if isinstance(value, str):

        if (
            value.startswith(('\t', '\r', '\n'))
            or value.lstrip().startswith(
                ('=', '+', '-', '@')
            )
        ):

            return "'" + value

    return value


# Generate Student Examination History CSV

def generate_student_csv(job_id, student_id, records):

    # Validate identifiers

    if type(job_id) is not int or job_id <= 0:
        raise ValueError('Invalid export job ID.')

    if type(student_id) is not int or student_id <= 0:
        raise ValueError('Invalid student ID.')

    if not isinstance(records, list):
        raise ValueError('Invalid export records.')

    # Ensure export directory exists

    EXPORT_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True
    )

    # Generate filename

    file_name = (
        f'student_{student_id}_export_{job_id}.csv'
    )

    file_path = EXPORT_DIRECTORY / file_name

    temporary_path = None

    try:

        # Write to a temporary file first

        with tempfile.NamedTemporaryFile(

            mode='w',

            newline='',

            encoding='utf-8-sig',

            dir=EXPORT_DIRECTORY,

            suffix='.tmp',

            delete=False

        ) as csv_file:

            temporary_path = Path(csv_file.name)

            writer = csv.writer(csv_file)

            # Write column headers

            writer.writerow(CSV_HEADERS)

            # Write examination records

            for record in records:

                if record['student_id'] != student_id:

                    raise ValueError(
                        'Export record ownership mismatch.'
                    )

                row = [

                    record['student_id'],

                    record['exam_name'],

                    record['course_name'],

                    record['exam_date'],

                    record['examiner_name'],

                    record['marks'],

                    record['status']

                ]

                writer.writerow([

                    sanitize_csv_value(value)

                    for value in row

                ])

        # Publish only the fully generated file

        os.replace(temporary_path, file_path)

    except Exception:

        if temporary_path is not None:

            temporary_path.unlink(missing_ok=True)

        raise

    return {

        'file_name': file_name,

        'file_path': str(file_path),

        'total_records': len(records)

    }