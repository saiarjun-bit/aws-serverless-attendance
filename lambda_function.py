import json
import csv
import boto3
import logging
import io
import os

from datetime import datetime, timezone
from urllib.parse import unquote_plus
from uuid import uuid4

s3 = boto3.client("s3")

logger = logging.getLogger()
logger.setLevel(logging.INFO)

INPUT_BUCKET = "aws-attendance-in-2462507"
OUTPUT_BUCKET = "aws-attendance-out-2462507"

REQUIRED_COLUMNS = {
    "student_id",
    "name",
    "classes_held",
    "classes_attended"
}


def lambda_handler(event, context):

    processed = 0
    skipped = 0

    for record in event.get("Records", []):

        bucket = record["s3"]["bucket"]["name"]
        key = unquote_plus(record["s3"]["object"]["key"])

        logger.info("Received file: %s", key)

        if bucket != INPUT_BUCKET:
            logger.warning("Unexpected input bucket")
            skipped += 1
            continue

        if not key.lower().endswith(".csv"):
            logger.warning("Skipped non-CSV file: %s", key)
            skipped += 1
            continue

        try:
            response = s3.get_object(
                Bucket=bucket,
                Key=key
            )

            content = response["Body"].read().decode("utf-8-sig")

            reader = csv.DictReader(
                io.StringIO(content),
                strict=True
            )

            if not REQUIRED_COLUMNS.issubset(
                reader.fieldnames or []
            ):
                raise ValueError("Missing required CSV columns")

            students = []

            for row in reader:

                held = int(row["classes_held"])
                attended = int(row["classes_attended"])

                if held <= 0 or attended < 0 or attended > held:
                    raise ValueError("Invalid attendance values")

                if not row["student_id"].strip() or not row["name"].strip():
                    raise ValueError("Missing student details")

                percentage = (attended / held) * 100

                students.append({
                    "student_id": row["student_id"],
                    "name": row["name"],
                    "attendance_percentage": percentage
                })

            if not students:
                raise ValueError("No student records found")

            average = sum(
                s["attendance_percentage"]
                for s in students
            ) / len(students)

            below_75 = [
                {
                    **s,
                    "attendance_percentage": round(
                        s["attendance_percentage"], 2
                    )
                }
                for s in students
                if s["attendance_percentage"] < 75
            ]

            summary = {
                "input_file": key,
                "total_students": len(students),
                "average_attendance_percentage": round(average, 2),
                "students_below_75": below_75
            }

            timestamp = datetime.now(timezone.utc).strftime(
                "%Y%m%d-%H%M%S-%f"
            )

            filename = os.path.basename(key)

            output_key = (
                f"{filename}-{timestamp}-{uuid4().hex[:8]}.json"
            )

            s3.put_object(
                Bucket=OUTPUT_BUCKET,
                Key=output_key,
                Body=json.dumps(summary, indent=4),
                ContentType="application/json"
            )

            logger.info("SUCCESS: Summary generated: %s", output_key)
            logger.info("Total students: %s", len(students))
            logger.info("Average attendance: %.2f%%", average)
            logger.info("Students below 75%%: %s", len(below_75))

            processed += 1

        except (ValueError, TypeError, csv.Error, AttributeError) as error:

            logger.error(
                "SKIPPED: Invalid file %s - %s",
                key,
                str(error)
            )

            skipped += 1

        except Exception:

            logger.exception("AWS processing error: %s", key)
            raise

    return {
        "statusCode": 200,
        "processed": processed,
        "skipped": skipped
    }