# Tech stack

> **Status: PROPOSED.** Taken from the Confluence page "Systems, data and key threats", which marks these AWS services as a proposed starting design to be confirmed against the course's live builds. Update this file and remove the "proposed" status once the stack is confirmed.

| Component | Purpose | Proposed AWS service | Tickets |
| --- | --- | --- | --- |
| Fan website and app | Public front door with login | CloudFront + S3 (static front end), AWS WAF with bot control | KAN-4, KAN-30 |
| Admin portal | Staff-only front door, separate address | CloudFront + S3, WAF, MFA required | KAN-6, KAN-31 |
| Identity | Sign-up, login, MFA, roles | Amazon Cognito (separate user pools for fans and staff) | KAN-15, KAN-16 |
| Back-end API | Single gateway: identity, role and club checks; audit logging | Containers on Amazon EKS behind API Gateway or an Application Load Balancer | KAN-17, KAN-20 |
| Partner API | Read-only availability and ticket validation | API Gateway with per-partner API keys and usage plans | KAN-7, KAN-37 |
| AI chatbot | Answers fan questions; can request a refund | Amazon Bedrock with Guardrails and a knowledge base of MatchPass policies | KAN-8, KAN-41 |
| Database | Structured data | Amazon RDS for PostgreSQL, encrypted, row-level security | KAN-21, KAN-43 |
| File store | Unstructured data and uploads | Amazon S3, encrypted, private, per-club prefixes | KAN-44 |
| Events | Sales and resale events for reporting | Amazon MSK (Kafka) | KAN-34 |
| Secrets and keys | Credentials, encryption keys | AWS Secrets Manager, AWS KMS | KAN-43 |
| Logging and monitoring | Audit and security logs | CloudTrail, CloudWatch, tamper-resistant audit log storage | KAN-48, KAN-49 |
| Infrastructure | Everything above | Terraform; dev, staging and production; torn down after each session | KAN-46 |
| CI/CD | Build, test, scan | GitHub Actions with secret, code, dependency, container and IaC scanning | KAN-47 |

## Still to decide

- Application language and framework for the back-end API and front ends.
- API Gateway or Application Load Balancer in front of EKS.
- Whether MSK is needed for the first build, or can wait.
