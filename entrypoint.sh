#!/bin/bash
set -e

KEY=/data/configdb/keyfile
[ -f "$KEY" ] || openssl rand -base64 756 > "$KEY"
chmod 400 "$KEY"
chown mongodb:mongodb "$KEY"

(
  until mongosh --quiet \
    -u "$MONGO_INITDB_ROOT_USERNAME" -p "$MONGO_INITDB_ROOT_PASSWORD" \
    --authenticationDatabase admin \
    --eval "try { rs.status() } catch (e) { rs.initiate({_id: 'rs0', members: [{_id: 0, host: 'db:27017'}]}) }" \
    > /dev/null 2>&1
  do
    sleep 2
  done
) &

exec docker-entrypoint.sh mongod --replSet rs0 --bind_ip_all --keyFile "$KEY"