import json
import config
from rag import search_policies


def load_movies():
    from hitl import load_state
    return load_state()["movies"]


def search_movies(query=""):
    movies = load_movies()
    query = query.strip().lower()

    results = [
        movie for movie in movies
        if not query
        or query in movie["title"].lower()
        or query in movie["genre"].lower()
        or query == movie["id"].lower()
    ]

    if not results:
        return {"error": "No matching movies found."}

    return {"movies": results}


def calculate_price(movie_id, quantity):
    if type(quantity) is not int or not 1 <= quantity <= 6:
        return {"error": "Quantity must be between 1 and 6."}

    for movie in load_movies():
        if movie["id"] == movie_id.upper():
            return {
                "movie": movie["title"],
                "quantity": quantity,
                "unit_price": movie["price"],
                "total_usd": round(movie["price"] * quantity, 2)
            }

    return {"error": "Movie not found."}


def book_tickets(movie_id, quantity):
    from hitl import create_pending
    return create_pending(movie_id, quantity)


def make_tool(name, description, properties, required):
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
                "additionalProperties": False
            }
        }
    }


TOOL_SPECS = [
    make_tool(
        "search_movies",
        "Find movies by title, ID or genre. Use an empty query to list all movies.",
        {"query": {"type": "string"}},
        ["query"]
    ),
    make_tool(
        "calculate_price",
        "Calculate the total ticket price for a movie.",
        {
            "movie_id": {"type": "string"},
            "quantity": {"type": "integer"}
        },
        ["movie_id", "quantity"]
    ),
    make_tool(
        "search_policies",
        "Retrieve theater policies and source citations.",
        {"query": {"type": "string"}},
        ["query"]
    ),
    make_tool(
        "book_tickets",
        "Create a pending booking request. Human approval is required.",
        {
            "movie_id": {"type": "string"},
            "quantity": {"type": "integer"}
        },
        ["movie_id", "quantity"]
    )
]


FUNCTIONS = {
    "search_movies": search_movies,
    "calculate_price": calculate_price,
    "search_policies": search_policies,
    "book_tickets": book_tickets
}


def execute_tool(name, arguments):
    if name not in FUNCTIONS:
        return {"error": "Unknown tool."}

    try:
        return FUNCTIONS[name](**arguments)
    except Exception as exc:
        return {
            "error": f"Tool execution failed: {type(exc).__name__}"
        }
