spark-submit --master yarn --deploy-mode cluster \
--py-files sbdl.zip \
--files conf/sbdl.conf,conf/spark.conf,log4j.properties \
--driver-cores 2 \
--driver-memory 3G \
--conf spark.driver.memoryOverhead=1G \
main.py qa 2022-08-03
