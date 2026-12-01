# Infrastruttura del monorepo (vedi la regola .claude/rules/terraform.md).

resource "aws_s3_bucket" "refund_reports" {
  bucket = "shop-refund-reports"

  tags = {
    team    = "payments"
    service = "refunds"
    env     = "prod"
  }
}
