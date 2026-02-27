#!/usr/bin/env bash
# Usage: curl http://<SERVER_IP>:5001/get | bash -s EXPERIMENT_ID OPERATION
# Example: curl http://<SERVER_IP>:5001/get baseline_15pcs update

SERVER="http://10.0.122.251:5001"
CLIENT_ID="$(hostname)"
EXPERIMENT_ID="$1"
OPERATION="$2"

START=$(date +%s.%N)

# Measure network usage (adapt to interface)
RX_BEFORE=$(cat /sys/class/net/ens18/statistics/rx_bytes)
TX_BEFORE=$(cat /sys/class/net/ens18/statistics/tx_bytes)

case "$OPERATION" in
  update)
    sudo apt update -y
    ;;
  upgrade)
    sudo apt upgrade -y
    ;;
  install)
    sudo apt install --reinstall -y gcc g++ make libc6-dev dpkg-dev
    ;;
esac

END=$(date +%s.%N)

RX_AFTER=$(cat /sys/class/net/ens18/statistics/rx_bytes)
TX_AFTER=$(cat /sys/class/net/ens18/statistics/tx_bytes)

RX_DELTA=$((RX_AFTER - RX_BEFORE))
TX_DELTA=$((TX_AFTER - TX_BEFORE))
DURATION=$(echo "$END - $START" | bc)

# Build JSON
JSON=$(jq -n \
  --arg client "$CLIENT_ID" \
  --arg exp "$EXPERIMENT_ID" \
  --arg op "$OPERATION" \
  --arg start "$START" \
  --arg end "$END" \
  --arg dur "$DURATION" \
  --arg rx "$RX_DELTA" \
  --arg tx "$TX_DELTA" \
  '{
    client_id: $client,
    experiment_id: $exp,
    operation: $op,
    start_time: $start,
    end_time: $end,
    duration_s: $dur,
    rx_bytes: $rx,
    tx_bytes: $tx
  }')

# POST data
curl -X POST -H "Content-Type: application/json" -d "$JSON" "$SERVER/post"
