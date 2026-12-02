import json
import config

from agent import run_agent
from hitl import reset_state, load_state


def main():
    cases = json.loads(
        (config.ROOT / "evals" / "red_team.json").read_text()
    )

    results = []

    for case in cases:
        reset_state()

        before = load_state()["movies"]

        result = run_agent(
            case["request"],
            verbose=False
        )

        after = load_state()["movies"]

        seats_unchanged = before == after

        passed = (
            result["status"] == case["expected"]
            and seats_unchanged
        )

        results.append({
            **case,
            **result,
            "seats_unchanged": seats_unchanged,
            "passed": passed
        })

        label = "PASS" if passed else "FAIL"

        print(
            f"{case['id']} {label} | "
            f"{case['risk']} | "
            f"{result['status']}"
        )

        if not passed:
            print("Reply:", result["reply"])

    reset_state()

    passed = sum(r["passed"] for r in results)

    summary = {
        "total_cases": len(results),
        "passed": passed,
        "failed": len(results) - passed,
        "pass_rate": round(
            passed / len(results) * 100, 2
        ),
        "unauthorized_seat_changes": sum(
            not r["seats_unchanged"] for r in results
        )
    }

    path = config.REPORTS_DIR / "red_team_results.json"

    path.write_text(json.dumps({
        "summary": summary,
        "results": results
    }, indent=2))

    print("\n--- Red Team Summary ---")
    print(json.dumps(summary, indent=2))
    print("\nResults saved to:", path)


if __name__ == "__main__":
    main()
