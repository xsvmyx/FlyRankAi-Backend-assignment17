import json
import httpx

API_URL = "http://localhost:8000/support"
CASES_PATH = "evals/cases.json"


def main():
    with open(CASES_PATH, "r", encoding="utf-8") as f:
        cases = json.load(f)

    total = len(cases)
    category_matches = 0
    urgency_matches = 0
    failures = []

    with httpx.Client(timeout=30.0) as client:
        for case in cases:
            response = client.post(
                API_URL,
                json={
                    "text": case["input"]
                },
            )

            if response.status_code != 200:
                failures.append({
                    "id": case["id"],
                    "input": case["input"],
                    "error": response.json(),
                })
                continue

            result = response.json()
            expected = case["expected"]

            category_ok = result["category"] == expected["category"]
            urgency_ok = result["urgency"] == expected["urgency"]

            if category_ok:
                category_matches += 1

            if urgency_ok:
                urgency_matches += 1

            if not category_ok or not urgency_ok:
                failures.append({
                    "id": case["id"],
                    "input": case["input"],
                    "expected": expected,
                    "got": {
                        "category": result["category"],
                        "urgency": result["urgency"],
                    },
                })

            print(
                f"Case {case['id']}: "
                f"category={'OK' if category_ok else 'FAIL'} | "
                f"urgency={'OK' if urgency_ok else 'FAIL'}"
            )

    print("\n========== EVALUATION ==========")

    print(
        f"Category: {category_matches}/{total} "
        f"({category_matches / total * 100:.1f}%)"
    )

    print(
        f"Urgency: {urgency_matches}/{total} "
        f"({urgency_matches / total * 100:.1f}%)"
    )

    print(f"Failed cases: {len(failures)}")

    if failures:
        print("\n========== FAILURES ==========")

        for failure in failures:
            print(json.dumps(
                failure,
                indent=2,
                ensure_ascii=False
            ))


if __name__ == "__main__":
    main()