
docker run --rm -i -e URL="$BACKUP_DB_URL" postgres:${PG_VERSION:-17} \
  sh -c 'pg_restore --clean --if-exists --no-owner -d "$URL"' < "$1"
