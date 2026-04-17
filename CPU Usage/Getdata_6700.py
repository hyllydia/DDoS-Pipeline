"""
1.python connect db and create table 6700_influx
2.Get data and save in 6700_influx
3.grafana get data from 10.7.13.201/influxdb
"""

import random
import time
from influxdb import InfluxDBClient


client = InfluxDBClient('10.7.13.201', 8086, timeout=10)
database_list = client.get_list_database()
print(database_list)
client.switch_database("sonicwall")


# def drop_measurement():
#     client.switch_database("sonicwall")
#     client.drop_measurement("6700_cpu_usage")


for i in range(1,10):
    json_body = [
        {
            "measurement": "test1",
            "tags": {
                    "db1": "1s",
                    "db2": "10s",
                    "db3": "average"
                },
            # "time": "2018-05-16T21:58:00Z",
            "fields": {
                    "Current_1s_CPU_Utilization": random.randint(1,10),
                    "Current_10s_CPU_Utilization": random.randint(1,10),
                    "Total_Average_CPU_Utilization": random.randint(1,10)

        }
        }
    ]
    client.write_points(json_body)
    print("save data to influxdb success!")
    time.sleep(5)




