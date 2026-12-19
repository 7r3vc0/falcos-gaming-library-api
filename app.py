from wsgiref import headers

from flask import Flask, request, send_file,jsonify
from flasgger import Swagger
app = Flask(__name__, static_folder="static")
app.config["SWAGGER"] = {
    "title": "Falco's Gaming Library API",
    "version": "1.0.0"
}

swagger_config = {
    "headers": [],
    "specs": [
        {
            "endpoint": 'apispec_1',
            "route": '/apispec_1.json',
        }
    ],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/docs/"
}
swagger = Swagger(app, config=swagger_config)
import os
import requests
import time

games = [
    {
        "id": 1,
        "title": "Halo Infinite",
        "platforms": "Xbox Series X",
        "players": 4,
        "completed": True,
        "boxArtUrl": None
    }
]


TWITCH_TOKEN_URL = "https://id.twitch.tv/oauth2/token"
IGDB_BASE_URL = "https://api.igdb.com/v4"

_twitch_token = None
_twitch_token_expires_at = 0

def get_twitch_token():
    global _twitch_token, _twitch_token_expires_at

    now = time.time()
    if _twitch_token and now < _twitch_token_expires_at - 60:
        return _twitch_token  # still valid

    client_id = os.environ.get("TWITCH_CLIENT_ID")
    client_secret = os.environ.get("TWITCH_CLIENT_SECRET")

    if not client_id or not client_secret:
        raise RuntimeError("Missing TWITCH_CLIENT_ID or TWITCH_CLIENT_SECRET env vars")

    resp = requests.post(
        TWITCH_TOKEN_URL,
        params={
            "client_id": client_id,
            "client_secret": client_secret,
            "grant_type": "client_credentials",
        },
    )
    resp.raise_for_status()
    data = resp.json()
    _twitch_token = data["access_token"]
    _twitch_token_expires_at = now + data["expires_in"]
    return _twitch_token

def get_game_cover(title, platform=None):
    client_id = os.environ.get("TWITCH_CLIENT_ID")

    try:
        token = get_twitch_token()

        headers = {
            "Client-ID": client_id,
            "Authorization": f"Bearer {token}"
        }

        body = (
            f'search "{title}"; '
            'fields name, cover.image_id, platforms.name; '
            'limit 10;'
        )

        response = requests.post(
            f"{IGDB_BASE_URL}/games",
            headers=headers,
            data=body,
            timeout=10
        )

        print("IGDB STATUS:", response.status_code)
        print("IGDB RESPONSE:", response.text)

        response.raise_for_status()

        results = response.json()

        if not results:
            return None

        selected_game = results[0]

        print("SELECTED GAME:", selected_game)

        cover = selected_game.get("cover")

        if not cover:
            return None

        image_id = cover.get("image_id")

        if not image_id:
            return None

        return (
            f"https://images.igdb.com/igdb/image/upload/"
            f"t_cover_big/{image_id}.jpg"
        )

    except Exception as error:
        print("IGDB ERROR:", error)
        return None

@app.route("/")
def index():
    """
    Serve the index page of the game library.
    ---
    tags:
      - Game Library
    responses:
        200:
            description: The index page of the game library
            schema:
                type: string
    """
    return send_file("index.html")

@app.route("/igdb-cover-test")
def igdb_cover_test():
    title = request.args.get("title")

    if not title:
        return jsonify({"error": "Title required"}), 400

    cover = get_game_cover(title)

    return jsonify({
        "title": title,
        "boxArtUrl": cover,
        "found": cover is not None
    })

@app.route("/games/<int:game_id>/boxart", methods=["POST"])
def fetch_boxart(game_id):
    game = next((g for g in games if g["id"] == game_id), None)
    if not game:
        return jsonify({"error": "Game not found"}), 404

    token = get_twitch_token()
    client_id = os.environ.get("TWITCH_CLIENT_ID")

    # this is where you build your IGDB request:
    # - use game["title"] and game["console"]
    # - pick the right platform
    # - read their docs for the exact body/fields
    headers = {
        "Client-ID": client_id,
        "Authorization": f"Bearer {token}",
    }

    # example IGDB call (pseudo, you'll adjust per docs)
    # resp = requests.post(
    #     f"{IGDB_BASE_URL}/games",
    #     headers=headers,
    #     data=f'fields name,platforms.name,cover.image_id; search "{game["title"]}";',
    # )

    # TODO: parse resp.json(), pick correct match by title+console,
    # then build a URL from cover.image_id (e.g., IGDB image CDN pattern)
    # If no confident match → leave boxArtUrl as None.

    # For now, let's assume you get a url:
    # cover_url = "https://..."  # from IGDB result

    cover_url = get_game_cover(game["title"], game["platforms"])

    if not cover_url:
        return jsonify({
            "message": "No box art found",
            "game": game
        }), 200

    game["boxArtUrl"] = cover_url

    return jsonify(game), 200

@app.route("/games", methods=["GET"])
def get_games():
    """
    Get all games.
    ---
    tags:
      - Game Library
    responses:
        200:
            description: A list of all games in the library
            schema:
                type: array
                items:
                    type: object
                    properties:
                        id:
                            type: integer
                        title:
                            type: string
                        console:
                            type: string
                        players:
                            type: integer
                        completed:
                            type: boolean
    """
    title = request.args.get("title")
    if title:
        filtered_games = [game for game in games if game["title"].lower() == title.lower()]
        return jsonify(filtered_games)
    return jsonify(games)   

@app.route("/games/<int:game_id>", methods=["GET"])
def get_game(game_id):
    """
    Get a game by its ID.
    ---
    tags:
      - Game Library
    parameters:
      - name: game_id
        in: path
        required: true
        schema:
          type: integer
    responses:
        200:
            description: The requested game
            schema:
                type: object
                properties:
                    id:
                        type: integer
                    title:
                        type: string
                    platforms:
                        type: string
                    boxArtUrl:
                        type: string
                    players:
                        type: integer
                    completed:
                        type: boolean
        404:
            description: Game not found
            schema:
                type: object
                properties:
                    error:
                        type: string
                    message:
                        type: string
    """
    game = next((game for game in games if game["id"] == game_id), None)
    if game:
        return jsonify(game)
    return jsonify({"error": "Game not found", "message": "The requested game does not exist"}), 404

@app.route("/games", methods=["POST"])
def create_game():
    """
    Create a new game.
    ---
    tags:
      - Game Library
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            title:
              type: string
            platforms:
              type: string
            players:
              type: integer
            completed:
              type: boolean
    responses:
        201:
            description: The created game
            schema:
                type: object
                properties:
                    id:
                        type: integer
                    title:
                        type: string
                    platforms:
                        type: string
                    players:
                        type: integer
                    completed:
                        type: boolean
        400:
            description: Invalid input
            schema:
                type: object
                properties:
                    error:
                        type: string
                    message:
                        type: string
    """
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid input",
            "message": "A valid JSON object is required"
        }), 400

    title = data.get("title")

    if not isinstance(title, str) or not title.strip():
        return jsonify({
            "error": "Invalid input",
            "message": "Title is required"
        }), 400

    platforms = data.get("platforms")

    if not isinstance(platforms, str) or not platforms.strip():
        return jsonify({
            "error": "Invalid input",
            "message": "Platforms is required"
        }), 400

    players = data.get("players")

    if type(players) is not int or players <= 0:
        return jsonify({
            "error": "Invalid input",
            "message": "Players must be a positive integer"
        }), 400
    
    completed = data.get("completed")
    if not isinstance(completed, bool):
        return jsonify({
            "error": "Invalid input",
            "message": "Completed is required"
        }), 400
    
    new_game = {
        "id": max(game["id"] for game in games) + 1 if games else 1,
        "title": title.strip(),
        "platforms": platforms.strip(),
        "players": players,
        "completed": completed,
        "boxArtUrl": get_game_cover(title.strip(), platforms.strip())
    }
    games.append(new_game)
    return jsonify(new_game), 201

@app.route("/games/<int:game_id>", methods=["PUT"])
def update_game(game_id):
    """
    Update an existing game.
    ---
    tags:
      - Game Library
    parameters:
      - name: game_id
        in: path
        required: true
        type: integer
        description: The ID of the game to update

      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - title
            - platforms
            - players
            - completed
          properties:
            title:
              type: string
              description: The title of the game

            platforms:
              type: string
              description: The platform the game is available on

            players:
              type: integer
              description: The number of players supported

            completed:
              type: boolean
              description: Whether the game has been completed

            boxArtUrl:
              type: string
              description: The URL of the game's box art

    responses:
        200:
            description: The updated game
            schema:
                type: object
                properties:
                    id:
                        type: integer
                    title:
                        type: string
                    platforms:
                        type: string
                    players:
                        type: integer
                    completed:
                        type: boolean
                    boxArtUrl:
                        type: string

        400:
            description: Invalid input
            schema:
                type: object
                properties:
                    error:
                        type: string
                    message:
                        type: string

        404:
            description: Game not found
            schema:
                type: object
                properties:
                    error:
                        type: string
                    message:
                        type: string
    """
    game = next((game for game in games if game["id"] == game_id), None)
    if not game:
        return jsonify({"error": "Game not found", "message": "The requested game does not exist"}), 404
    
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({
            "error": "Invalid input",
            "message": "A valid JSON object is required"
        }), 400

    title = data.get("title")

    if not isinstance(title, str) or not title.strip():
        return jsonify({
            "error": "Invalid input",
            "message": "Invalid title provided"
        }), 400
    
    platforms = data.get("platforms")

    if not isinstance(platforms, str) or not platforms.strip():
        return jsonify({
            "error": "Invalid input",
            "message": "Invalid platforms provided"
        }), 400

    players = data.get("players")

    if type(players) is not int or players <= 0:
        return jsonify({
            "error": "Invalid input",
            "message": "Invalid number of players provided"
        }), 400
    
    completed = data.get("completed")
   
    if not isinstance(completed, bool):
        return jsonify({
            "error": "Invalid input",
            "message": "Invalid completed status provided"
        }), 400
    

    game["title"] = title.strip()
    game["platforms"] = platforms.strip()
    game["players"] = players
    game["completed"] = completed
    game["boxArtUrl"] = data.get("boxArtUrl", game.get("boxArtUrl"))

    return jsonify(game), 200

@app.route("/games/<int:game_id>", methods=["DELETE"])
def delete_game(game_id):
    """
    Delete a game by its ID.
    ---
    tags:
      - Game Library
    parameters:
      - name: game_id
        in: path
        required: true
        type: integer
    responses:
        204:
            description: The game has been successfully deleted
           
        404:
            description: Game not found
            schema:
                type: object
                properties:
                    error:
                        type: string
                    message:
                        type: string
    """
    global games
    game = next((game for game in games if game["id"] == game_id), None)
    if not game:
        return jsonify({"error": "Game not found", "message": "The requested game does not exist"}), 404
    games = [g for g in games if g["id"] != game_id]

    return "",204

if __name__ == "__main__":
    app.run(debug=True)