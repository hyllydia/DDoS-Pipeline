"""
1.python connect database "sonicwall" and create table firewall_type+cpu_memory
2.Get data and save data in firewall_type+cpu_memory
3.grafana get data from 10.7.13.201/influxdb
"""

from influxdb import InfluxDBClient
influx_ip="10.7.13.201"
influx_database="sonicwall"
tags_verbose={}

try:
    client = InfluxDBClient(influx_ip, 8086, timeout=10)
    database_list = client.get_list_database()
except Exception as e:
    print("connect InfluxDB failed", e)
def drop_measurement(firewall_type):
    client.switch_database(influx_database)
    client.drop_measurement(firewall_type+"_cpu_usage")
    client.drop_measurement(firewall_type+"_memory_usage")
    client.drop_measurement(firewall_type + "_memory_verbose")


def save_to_influxdb_cpu(firewall_type,value1,value2,value3):
    client.switch_database(influx_database)
    json_body = [
        {
            "measurement": firewall_type+"_cpu_usage",
            "tags": {
                    "db1": "1s",
                    "db2": "10s",
                    "db3": "average"
            },
            # "time": "2018-05-16T21:58:00Z",
            "fields": {
                    "Current_1s_CPU_Utilization": value1,
                    "Current_10s_CPU_Utilization": value2,
                    "Total_Average_CPU_Utilization": value3
        }

        }
    ]
    client.write_points(json_body)
    print("save data to influxdb_cpu success!")

def save_to_influxdb_memory(firewall_type,value1,value2,value3,value4):
    client.switch_database(influx_database)
    json_body = [
        {
            "measurement": firewall_type+"_memory_usage",
            "tags": {
                    "db1": "Total",
                    "db2": "Free",
                    "db3": "Available",
                    "db4": "All Available"
            },
            # "time": "2018-05-16T21:58:00Z",
            "fields": {
                    "Total system memory": value1,
                    "Free system memory": value2,
                    "Available system memory": value3,
                    "All Available memory": value4
        }

        }
    ]
    client.write_points(json_body)
    print("save data to influxdb_memory success!")

def save_to_influxdb_memory_verbose(firewall_type,**kwargs):
    client.switch_database(influx_database)
    for key  in kwargs.keys():
        list_key = list(kwargs.keys())
        key_db = "db" + str(list_key.index(key)+1)
        tags_verbose[key_db] = key
    #print(tags_verbose)
    json_body=[
        {
            "measurement": firewall_type+"_memory_verbose",
            "tags":tags_verbose,
            "fields":kwargs
        }
    ]
    client.write_points(json_body)
    print("save data to influxdb_memory_verbose success!")
