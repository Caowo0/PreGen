#!/bin/bash
# ============================================
#  Leaves PreGen Server - Optimized for chunk generation
#  Daytona Sandbox / Linux
# ============================================
# Adjust -Xms/-Xmx to match your sandbox RAM allocation
# Check cores: nproc

java -Xms4G -Xmx4G \
  -XX:+UseG1GC \
  -XX:+ParallelRefProcEnabled \
  -XX:MaxGCPauseMillis=200 \
  -XX:+UnlockExperimentalVMOptions \
  -XX:+DisableExplicitGC \
  -XX:+AlwaysPreTouch \
  -XX:G1NewSizePercent=30 \
  -XX:G1MaxNewSizePercent=40 \
  -XX:G1HeapRegionSize=8m \
  -XX:G1ReservePercent=20 \
  -XX:G1MixedGCCountTarget=8 \
  -XX:InitiatingHeapOccupancyPercent=15 \
  -XX:G1MixedGCLiveThresholdPercent=90 \
  -XX:SurvivorRatio=32 \
  -XX:MaxTenuringThreshold=1 \
  -XX:+AlwaysActAsServerClassMachine \
  -XX:+UseStringDeduplication \
  -Dfile.encoding=UTF-8 \
  -jar server.jar nogui
