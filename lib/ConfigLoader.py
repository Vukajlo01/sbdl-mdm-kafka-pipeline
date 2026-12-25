import configparser
import os

from pyspark import SparkConf


def get_config(env):
    config = configparser.ConfigParser()
    # secrets.conf is optional and git-ignored; it holds the Kafka credentials
    config.read(["conf/sbdl.conf", "conf/secrets.conf"])
    conf = {}
    for (key, val) in config.items(env):
        conf[key] = val
    # Environment variables take precedence over config files
    for key, env_var in (("kafka.api_key", "KAFKA_API_KEY"), ("kafka.api_secret", "KAFKA_API_SECRET")):
        if os.environ.get(env_var):
            conf[key] = os.environ[env_var]
    return conf


def get_spark_conf(env):
    spark_conf = SparkConf()
    config = configparser.ConfigParser()
    config.read("conf/spark.conf")

    for (key, val) in config.items(env):
        spark_conf.set(key, val)
    return spark_conf


def get_data_filter(env, data_filter):
    conf = get_config(env)
    return "true" if conf[data_filter] == "" else conf[data_filter]
