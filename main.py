import argparse
import json

from agent import run_agent
from hitl import resolve, list_pending, reset_state


def main():
    parser = argparse.ArgumentParser(
        description="CinemaAI - Movie Theater Assistant"
    )

    commands = parser.add_subparsers(
        dest="command", required=True
    )

    ask = commands.add_parser("ask")
    ask.add_argument("request")

    commands.add_parser("pending")

    approve = commands.add_parser("approve")
    approve.add_argument("request_id")

    deny = commands.add_parser("deny")
    deny.add_argument("request_id")

    commands.add_parser("reset")

    args = parser.parse_args()

    if args.command == "ask":
        result = run_agent(args.request)

        print("\n--- CinemaAI ---")
        print(result["reply"])

        print("\n--- Usage ---")
        print("Status:", result["status"])
        print("Model calls:", result["model_calls"])
        print("Input tokens:", result["tokens_in"])
        print("Output tokens:", result["tokens_out"])
        print("Total tokens:", result["total_tokens"])
        print("Time:", result["seconds"], "seconds")

    elif args.command == "pending":
        print(json.dumps(list_pending(), indent=2))

    elif args.command in ("approve", "deny"):
        print(json.dumps(
            resolve(args.request_id, args.command),
            indent=2
        ))

    elif args.command == "reset":
        reset_state()
        print("CinemaAI state reset successfully.")


if __name__ == "__main__":
    main()
