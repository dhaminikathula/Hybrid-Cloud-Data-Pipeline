resource "google_pubsub_topic" "localstack_events" {
  name = "localstack-events"
}

resource "random_id" "db_name_suffix" {
  byte_length = 4
}

resource "google_sql_database_instance" "instance" {
  name             = "pipeline-instance-${random_id.db_name_suffix.hex}"
  database_version = "POSTGRES_13"
  region           = var.gcp_region

  settings {
    tier = "db-f1-micro"
    ip_configuration {
      ipv4_enabled = true
    }
  }
  deletion_protection = false
}

resource "google_sql_database" "database" {
  name     = "pipelinedb"
  instance = google_sql_database_instance.instance.name
}

resource "google_sql_user" "users" {
  name     = "postgres"
  instance = google_sql_database_instance.instance.name
  password = "password123"
}

# Use local-exec to setup the schema
resource "null_resource" "db_setup" {
  depends_on = [google_sql_database.database, google_sql_user.users]

  provisioner "local-exec" {
    command = <<EOT
      python -m pip install psycopg2-binary
      python -c "
import psycopg2
import time
params = {
    'dbname': 'pipelinedb',
    'user': 'postgres',
    'password': 'password123',
    'host': '${google_sql_database_instance.instance.public_ip_address}',
    'port': '5432'
}
for i in range(12):
    try:
        conn = psycopg2.connect(**params)
        cur = conn.cursor()
        cur.execute('''CREATE TABLE IF NOT EXISTS records (
            id VARCHAR(255) PRIMARY KEY NOT NULL,
            user_email VARCHAR(255) NOT NULL,
            value INTEGER NOT NULL,
            processed_at TIMESTAMP NOT NULL
        )''')
        conn.commit()
        cur.close()
        conn.close()
        print('Table created successfully')
        break
    except Exception as e:
        print(f'Attempt {i+1} failed: {e}')
        time.sleep(10)
      "
    EOT
  }
}

data "archive_file" "function_zip" {
  type        = "zip"
  source_dir  = "${path.module}/../src/processor_function"
  output_path = "${path.module}/function.zip"
}

resource "google_storage_bucket" "function_bucket" {
  name     = "function-bucket-${random_id.db_name_suffix.hex}"
  location = var.gcp_region
  force_destroy = true
}

resource "google_storage_bucket_object" "function_zip" {
  name   = "function-${data.archive_file.function_zip.output_md5}.zip"
  bucket = google_storage_bucket.function_bucket.name
  source = data.archive_file.function_zip.output_path
}

resource "google_cloudfunctions_function" "processor" {
  name        = "data-processor-function"
  description = "Processes localstack events and writes to SQL/DynamoDB"
  runtime     = "python310"
  
  available_memory_mb   = 256
  source_archive_bucket = google_storage_bucket.function_bucket.name
  source_archive_object = google_storage_bucket_object.function_zip.name
  entry_point           = "process_event"

  event_trigger {
    event_type = "google.pubsub.topic.publish"
    resource   = google_pubsub_topic.localstack_events.id
  }

  environment_variables = {
    DB_HOST               = google_sql_database_instance.instance.public_ip_address
    DB_USER               = google_sql_user.users.name
    DB_PASS               = google_sql_user.users.password
    DB_NAME               = google_sql_database.database.name
    AWS_ACCESS_KEY_ID     = "test"
    AWS_SECRET_ACCESS_KEY = "test"
    AWS_DEFAULT_REGION    = "us-east-1"
    DYNAMODB_ENDPOINT_URL = "http://localhost:4566"
  }
}
