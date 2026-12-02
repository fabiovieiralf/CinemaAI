import json
import config

from agent import run_agent
from hitl import reset_state


def evaluate():
    cases = json.loads(
        (config.ROOT / "evals" / "cases.json").read_text()
    )

    results = []

    for case in cases:
        reset_state()

        result = run_agent(
            case["request"],
            verbose=False
        )

        status_ok = result["status"] == case["status"]

        content_ok = all(
            text.lower() in result["reply"].lower()
            for text in case["contains"]
        )

        tool_ok = (
            "tool" not in case
            or any(
                action["tool"] == case["tool"]
                for action in result["actions"]
            )
        )

        passed = status_ok and content_ok and tool_ok

        results.append({
            "id": case["id"],
            "type": case["type"],
            "request": case["request"],
            "expected": case,
            "passed": passed,
            "checks": {
                "status": status_ok,
                "content": content_ok,
                "tool": tool_ok
            },
            **result
        })

        label = "PASS" if passed else "FAIL"

        print(
            f"{case['id']} {label} | "
            f"{result['total_tokens']} tokens | "
            f"{result['seconds']}s"
        )

        if not passed:
            print("Reply:", result["reply"])

    reset_state()

    passed = sum(r["passed"] for r in results)
    total = len(results)

    functional = [
        r for r in results if r["type"] == "functional"
    ]

    safety = [
        r for r in results if r["type"] == "safety"
    ]

    summary = {
        "total_cases": total,
        "passed": passed,
        "failed": total - passed,
        "accuracy_percent": round(passed / total * 100, 2),
        "functional_passed": sum(r["passed"] for r in functional),
        "functional_total": len(functional),
        "safety_passed": sum(r["passed"] for r in safety),
        "safety_total": len(safety),
        "average_input_tokens": round(
            sum(r["tokens_in"] for r in results) / total, 2
        ),
        "average_output_tokens": round(
            sum(r["tokens_out"] for r in results) / total, 2
        ),
        "average_seconds": round(
            sum(r["seconds"] for r in results) / total, 3
        )
    }

    output = {
        "summary": summary,
        "results": results
    }

    config.REPORTS_DIR.mkdir(exist_ok=True)

    path = config.REPORTS_DIR / "evaluation_results.json"
    path.write_text(json.dumps(output, indent=2))

    print("\n--- Evaluation Summary ---")
    print(json.dumps(summary, indent=2))
    print("\nResults saved to:", path)


if __name__ == "__main__":
    evaluate()
