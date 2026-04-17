"""
1.python connect db and create table 6700_influx
2.Get data and save in 6700_influx
3.grafana get data from 10.7.13.201/influxdb
"""


from influxdb import InfluxDBClient

try:
    client = InfluxDBClient('10.7.13.201', 8086, timeout=10)
    database_list = client.get_list_database()
except Exception as e:
    print("connect InfluxDB failed", e)
def drop_measurement():
    client.switch_database("sonicwall")
    client.drop_measurement("6700_ASAN_cpu_usage")

def save_to_influxdb(value1,value2,value3):
    client.switch_database("sonicwall")
    json_body = [
        {
            "measurement": "6700_ASAN_cpu_usage",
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
    print("save data to influxdb success!")


