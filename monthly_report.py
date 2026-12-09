from html import escape


def build_monthly_report_email(report):

    month = report['month_name']
    year = report['year']

    subject = f'GradeX Monthly Activity Report - {month} {year}'

    metrics = [
        ('Conducted Examinations',
         report['conducted_examinations']),

        ('Evaluated Students',
         report['evaluated_students']),

        ('Total Bookings',
         report['total_bookings']),

        ('Completed Bookings',
         report['completed_bookings']),

        ('Evaluated Bookings',
         report['evaluated_bookings']),

        ('Pending Evaluations',
         report['pending_evaluations']),

        ('Active Bookings',
         report['active_bookings']),

        ('Cancelled Bookings',
         report['cancelled_bookings'])
    ]

    # Plain text version
    body = (
        f"Dear {report['admin_name']},\n\n"
        f"Monthly Activity Report - {month} {year}\n"
        f"Period: {report['period_start']} "
        f"to {report['period_end']}\n\n"
    )

    for label, value in metrics:
        body += f"{label}: {value}\n"

    body += "\nMost Active Examiners:\n"

    examiners = report['most_active_examiners']

    if examiners:

        for rank, examiner in enumerate(examiners, 1):

            body += (
                f"{rank}. {examiner['examiner_name']} - "
                f"{examiner['evaluated_bookings']} evaluations\n"
            )

    else:
        body += "No examiner activity recorded.\n"

    body += (
        "\nRegards,\n"
        "GradeX Examination Portal\n\n"
        "This is an automatically generated report."
    )

    # HTML statistics table
    metric_rows = ""

    for label, value in metrics:

        metric_rows += f"""
        <tr>
            <td style="padding:12px;
                       border-bottom:1px solid #ddd;">
                {escape(label)}
            </td>
            <td style="padding:12px;
                       border-bottom:1px solid #ddd;
                       text-align:center;
                       font-weight:bold;">
                {escape(str(value))}
            </td>
        </tr>
        """

    # HTML examiner activity table
    examiner_rows = ""

    for rank, examiner in enumerate(examiners, 1):

        examiner_rows += f"""
        <tr>
            <td style="padding:12px;
                       border-bottom:1px solid #ddd;">
                {rank}
            </td>
            <td style="padding:12px;
                       border-bottom:1px solid #ddd;">
                {escape(examiner['examiner_name'])}
            </td>
            <td style="padding:12px;
                       border-bottom:1px solid #ddd;
                       text-align:center;">
                {examiner['evaluated_bookings']}
            </td>
        </tr>
        """

    if not examiners:

        examiner_rows = """
        <tr>
            <td colspan="3"
                style="padding:15px;text-align:center;">
                No examiner activity recorded.
            </td>
        </tr>
        """

    html_body = f"""
    <!DOCTYPE html>
    <html>
    <body style="margin:0;
                 padding:20px;
                 background:#f3f5f9;
                 font-family:Arial,sans-serif;
                 color:#333;">

        <div style="max-width:700px;
                    margin:auto;
                    background:white;
                    border:1px solid #ddd;">

            <div style="background:#142c4c;
                        color:white;
                        padding:25px;">

                <h1 style="margin:0;">GradeX</h1>

                <p>Examination Management Portal</p>

                <h2>Monthly Activity Report</h2>

                <p>{escape(month)} {year}</p>

            </div>

            <div style="padding:25px;">

                <p>
                    Dear {escape(report['admin_name'])},
                </p>

                <p>
                    Please find below the monthly
                    examination activity report.
                </p>

                <p>
                    <strong>Reporting Period:</strong>
                    {escape(report['period_start'])}
                    to
                    {escape(report['period_end'])}
                </p>

                <h2 style="color:#142c4c;">
                    Examination Statistics
                </h2>

                <table style="width:100%;
                              border-collapse:collapse;">

                    <tr style="background:#142c4c;
                               color:white;">

                        <th style="padding:12px;
                                   text-align:left;">
                            Metric
                        </th>

                        <th style="padding:12px;">
                            Count
                        </th>

                    </tr>

                    {metric_rows}

                </table>

                <h2 style="color:#142c4c;
                           margin-top:30px;">
                    Most Active Examiners
                </h2>

                <table style="width:100%;
                              border-collapse:collapse;">

                    <tr style="background:#142c4c;
                               color:white;">

                        <th style="padding:12px;">
                            Rank
                        </th>

                        <th style="padding:12px;">
                            Examiner
                        </th>

                        <th style="padding:12px;">
                            Evaluations
                        </th>

                    </tr>

                    {examiner_rows}

                </table>

                <p style="margin-top:30px;">
                    Regards,<br>
                    <strong>
                        GradeX Examination Portal
                    </strong>
                </p>

            </div>

            <div style="background:#f3f5f9;
                        padding:20px;
                        text-align:center;
                        font-size:12px;
                        color:#666;">

                This is an automatically generated report.

                <br>

                Generated at:
                {escape(report['generated_at'][:19])} IST

            </div>

        </div>

    </body>
    </html>
    """

    return subject, body, html_body