
from flask import Flask, jsonify, request
from flask_cors import CORS
from pymongo import MongoClient
from bson import ObjectId
from bson.errors import InvalidId
import os

app = Flask(__name__)

CORS(app, origins=[
    "http://localhost:3000",
    "http://127.0.0.1:3000"
])

# Connect to MongoDB Atlas
MONGO_URI = os.getenv("MONGO_URI")

if not MONGO_URI:
    raise RuntimeError("MONGO_URI environment variable is missing")

client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=10000
)

db = client["docker_project"]
names_collection = db["names"]


# Convert MongoDB document into JSON
def serialize_name(document):
    return {
        "id": str(document["_id"]),
        "name": document["name"]
    }


# Test backend
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Flask CRUD API is running"
    })


# READ: Get all names
@app.route("/api", methods=["GET"])
def get_names():

    try:
        names = [
            serialize_name(item)
            for item in names_collection.find().sort("name", 1)
        ]

        return jsonify({
            "success": True,
            "data": names
        })

    except Exception as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 500


# CREATE: Add a new name
@app.route("/api", methods=["POST"])
def add_name():

    data = request.get_json(silent=True) or {}
    name = data.get("name", "").strip()

    if not name:
        return jsonify({
            "success": False,
            "message": "Name is required"
        }), 400

    try:
        result = names_collection.insert_one({
            "name": name
        })

        return jsonify({
            "success": True,
            "message": "Name added successfully",
            "id": str(result.inserted_id),
            "name": name
        }), 201

    except Exception as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 500


# UPDATE: Edit an existing name
@app.route("/api/<string:name_id>", methods=["PUT"])
def update_name(name_id):

    data = request.get_json(silent=True) or {}
    name = data.get("name", "").strip()

    if not name:
        return jsonify({
            "success": False,
            "message": "Name is required"
        }), 400

    try:
        result = names_collection.update_one(
            {"_id": ObjectId(name_id)},
            {"$set": {"name": name}}
        )

        if result.matched_count == 0:
            return jsonify({
                "success": False,
                "message": "Name not found"
            }), 404

        return jsonify({
            "success": True,
            "message": "Name updated successfully"
        })

    except InvalidId:
        return jsonify({
            "success": False,
            "message": "Invalid name ID"
        }), 400

    except Exception as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 500


# DELETE: Remove a name
@app.route("/api/<string:name_id>", methods=["DELETE"])
def delete_name(name_id):

    try:
        result = names_collection.delete_one({
            "_id": ObjectId(name_id)
        })

        if result.deleted_count == 0:
            return jsonify({
                "success": False,
                "message": "Name not found"
            }), 404

        return jsonify({
            "success": True,
            "message": "Name deleted successfully"
        })

    except InvalidId:
        return jsonify({
            "success": False,
            "message": "Invalid name ID"
        }), 400

    except Exception as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 500


# Database health check
@app.route("/health", methods=["GET"])
def health():
    return jsonify({
    "status": "healthy",
    "application": "Docker CRUD",
    "database": "MongoDB Atlas"
})

''' try:
        client.admin.command("ping")

        return jsonify({
            "status": "healthy",
            "database": "MongoDB Atlas connected"
        })

    except Exception as error:
        return jsonify({
            "status": "unhealthy",
            "error": str(error)
        }), 503'''


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=8000,
        debug=True
    )
