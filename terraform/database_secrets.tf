resource "aws_db_subnet_group" "db_subnets" {
  name       = "autodealer-db-subnet-group"
  subnet_ids = [aws_subnet.private_1.id, aws_subnet.private_2.id]
}

resource "aws_db_instance" "postgres" {
  identifier             = "autodealer-db"
  engine                 = "postgres"
  engine_version         = "15"
  instance_class         = "db.t3.micro"
  allocated_storage      = 20
  db_name                = "autodealer"
  username               = "dealeruser"
  password               = random_password.db_password.result
  db_subnet_group_name   = aws_db_subnet_group.db_subnets.name
  vpc_security_group_ids = [aws_security_group.rds_sg.id]
  skip_final_snapshot    = true
  publicly_accessible    = false
}

# Store Database URL securely in AWS Secrets Manager
resource "aws_secretsmanager_secret" "db_secret" {
  name                    = "autodealer/database-url-v1"
  recovery_window_in_days = 0
}

resource "aws_secretsmanager_secret_version" "db_secret_val" {
  secret_id     = aws_secretsmanager_secret.db_secret.id
  secret_string = "postgresql://dealeruser:${random_password.db_password.result}@${aws_db_instance.postgres.endpoint}/autodealer"
}
