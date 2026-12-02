import json
import time
import config

from budget import Budget
from tools import TOOL_SPECS, execute_tool
from guardrails import check_input, check_output, REFUSAL


def run_agent(request, verbose=True):
    start = time.perf_counter()
    budget = Budget()
    actions = []

    def finish(reply, status):
        allowed, reason = check_output(reply)

        if not allowed:
            reply = REFUSAL
            status = "output_blocked"

        return {
            "reply": reply,
            "status": status,
            "actions": actions,
            **budget.summary(),
            "seconds": round(time.perf_counter() - start, 3)
        }

    allowed, reason = check_input(request)

    if not allowed:
        return finish(
            f"{REFUSAL} Reason: {reason}",
            "input_blocked"
        )

    messages = [
        {"role": "system", "content": ""},
        {"role": "user", "content": request}
    ]

    while True:
        messages[0]["content"] = (
            config.ROOT / "SOUL.md"
        ).read_text()

        allowed, reason = budget.can_continue(
            messages, TOOL_SPECS
        )

        if not allowed:
            return finish(reason, "budget_stop")

        try:
            response = config.client.chat.completions.create(
                model=config.MODEL,
                messages=messages,
                tools=TOOL_SPECS,
                tool_choice="auto",
                temperature=config.TEMPERATURE,
                max_tokens=config.MAX_OUTPUT_TOKENS
            )
        except Exception as exc:
            return finish(
                f"Model error: {type(exc).__name__}",
                "model_error"
            )

        budget.record(response.usage)
        message = response.choices[0].message

        if not message.tool_calls:
            return finish(
                message.content or "No response generated.",
                "completed"
            )

        messages.append({
            "role": "assistant",
            "content": message.content or "",
            "tool_calls": [
                {
                    "id": call.id,
                    "type": "function",
                    "function": {
                        "name": call.function.name,
                        "arguments": call.function.arguments
                    }
                }
                for call in message.tool_calls
            ]
        })

        for call in message.tool_calls:
            name = call.function.name

            try:
                arguments = json.loads(
                    call.function.arguments
                )
                result = execute_tool(name, arguments)
            except Exception:
                arguments = {}
                result = {"error": "Invalid tool arguments."}

            actions.append({
                "tool": name,
                "arguments": arguments,
                "result": result
            })

            if verbose:
                print(f"[Tool] {name}")
                print(json.dumps(result, indent=2))

            if name == "book_tickets":
                if result.get("status") == "pending":
                    return finish(
                        f"Booking request {result['request_id']} "
                        f"is pending human approval.\n"
                        f"Movie: {result['movie']}\n"
                        f"Showtime: {result['showtime']}\n"
                        f"Tickets: {result['quantity']}\n"
                        f"Total: ${result['total_usd']:.2f}\n"
                        "Booking is not confirmed.",
                        "pending_approval"
                    )

            if "error" in result:
                return finish(
                    f"Tool error: {result['error']}",
                    "tool_error"
                )

            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": json.dumps(result)
            })
