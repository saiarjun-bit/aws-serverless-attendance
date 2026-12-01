
# Event-Driven Serverless Attendance Processing on AWS

## Project Overview
An automated serverless attendance processing system using
AWS S3, AWS Lambda, IAM, CloudWatch and Terraform.

## Technologies Used
- Amazon S3
- AWS Lambda
- AWS IAM
- Amazon CloudWatch
- Terraform
- Python 3.13
- PowerShell
- AWS CLI

## Architecture
CSV Upload -> S3 Input Bucket -> AWS Lambda -> S3 Output Bucket

CloudWatch records processing results and errors.

## Features
- Infrastructure provisioning using Terraform
- Automatic CSV processing using S3 events
- Attendance percentage calculation
- Detection of students below 75% attendance
- Timestamped JSON summary generation
- Least-privilege IAM permissions
- Invalid file handling
- Performance monitoring
- Automated infrastructure cleanup

## AWS Configuration
- Region: ap-southeast-2 (Sydney)
- Input bucket: aws-attendance-in-2462507
- Output bucket: aws-attendance-out-2462507
- Lambda: attendance-processor
- Execution role: attendance-lambda-role

## Deployment
1. Configure AWS CLI.
2. Run terraform init.
3. Run terraform validate.
4. Run terraform plan.
5. Run terraform apply.
6. Create the Lambda execution role.
7. Deploy lambda_function.py.
8. Configure the S3 trigger.
9. Upload the sample CSV.

## Functional Testing
| Test | Result |
|------|--------|
| Valid CSV | Passed |
| Missing column CSV | Passed |
| Non-CSV file | Passed |

## Output Results
- Total students: 5
- Average attendance: 79%
- Students below 75%: 2

## Preliminary Performance Results
| Metric | First Upload | Immediate Upload |
|--------|--------------|------------------|
| End-to-end latency | 5474.82 ms | 5300.17 ms |
| Lambda duration | 426.43 ms | 84.78 ms |
| Memory | 128 MB | 128 MB |

These preliminary tests do not establish a confirmed
cold start after 20 minutes of inactivity.

## Security
- Public access blocked on both buckets
- Least-privilege IAM execution policy
- Output bucket versioning
- Input object expiration after 7 days
- Credentials excluded from GitHub

## Resource Cleanup
The initial Terraform destroy failed because the
S3 buckets contained objects and object versions.
After enabling force_destroy and applying the changes,
all six Terraform resources were successfully destroyed.

## Deployment Limitation
Sydney was used because the AWS account's service control
policy prevented deployment in the Mumbai region.

Google Cloud implementation was omitted based on
revised faculty instructions.

## Author
Barath C G - 2462507
CHRIST (Deemed to be University)
