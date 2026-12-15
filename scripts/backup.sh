
mkdir -p backups && docker run --rm -e URL="$BACKUP_DB_URL" postgres:${PG_VERSION:-17} \
  sh -c 'pg_dump "$URL" --schema=public -Fc --no-owner' > backups/finecast-$(date +%F).dump && echo "OK: backups/"
