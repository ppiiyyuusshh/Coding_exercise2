from flask import Flask, jsonify, request, abort
from datetime import datetime
from uuid import uuid4
import os

LOG_DIR = "./logs"

app = Flask(__name__)

LOGS = []


def parse_logs():
    LOGS.clear()

    for file_name in os.listdir(LOG_DIR):
        file_path = os.path.join(LOG_DIR, file_name)

        if not os.path.isfile(file_path):
            continue

        with open(file_path, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()
                if not line:
                    continue

                try:
                    timestamp, level, component, message = line.split("\t", 3)

                    LOGS.append({
                        "log_id": str(uuid4()),
                        "timestamp": datetime.strptime(
                            timestamp, "%Y-%m-%d %H:%M:%S"
                        ),
                        "level": level,
                        "component": component,
                        "message": message,
                    })
                except ValueError:
                    continue


parse_logs()


def parse_datetime(value):
    try:
        return datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        abort(400, description="Invalid datetime format. Use YYYY-MM-DD HH:MM:SS")


@app.route("/logs", methods=["GET"])
def get_logs():
    level = request.args.get("level")
    component = request.args.get("component")
    start_time = request.args.get("start_time")
    end_time = request.args.get("end_time")

    results = LOGS

    if level:
        results = [log for log in results if log["level"] == level]

    if component:
        results = [log for log in results if log["component"] == component]

    if start_time:
        start_dt = parse_datetime(start_time)
        results = [log for log in results if log["timestamp"] >= start_dt]

    if end_time:
        end_dt = parse_datetime(end_time)
        results = [log for log in results if log["timestamp"] <= end_dt]

    response = []
    for log in results:
        response.append({
            **log,
            "timestamp": log["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
        })

    return jsonify(response)


@app.route("/logs/<log_id>", methods=["GET"])
def get_log_by_id(log_id):
    for log in LOGS:
        if log["log_id"] == log_id:
            return jsonify({
                **log,
                "timestamp": log["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
            })

    abort(404, description="Log entry not found")


@app.route("/logs/stats", methods=["GET"])
def get_log_stats():
    level_counts = {}
    component_counts = {}

    for log in LOGS:
        level_counts[log["level"]] = level_counts.get(log["level"], 0) + 1
        component_counts[log["component"]] = component_counts.get(log["component"], 0) + 1

    return jsonify({
        "total_logs": len(LOGS),
        "logs_per_level": level_counts,
        "logs_per_component": component_counts,
    })


if __name__ == "__main__":
    app.run(debug=True)
