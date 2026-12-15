#!/bin/zsh
# Validation rejections recorded in a Wukong staging DB, grouped by job type, scope, reason, type and field.
db=$1
sqlite3 -header -column "$db" "SELECT j.job_type, r.rejection_scope AS scope, r.rejection_reason AS reason, r.type_name, r.field_name, SUM(r.rejection_count) AS n FROM extraction_rejections r JOIN extraction_jobs j ON j.job_id = r.job_id GROUP BY 1,2,3,4,5 ORDER BY n DESC;"
echo; echo "jobs by type and status:"; sqlite3 -header -column "$db" "SELECT job_type, job_status, COUNT(*) AS jobs FROM extraction_jobs GROUP BY 1,2;"
echo; echo "tables:"; sqlite3 "$db" ".tables"
