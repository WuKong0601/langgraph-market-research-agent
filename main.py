"""CLI entry point — run the research pipeline from the terminal."""
import sys
import uuid
from src.graph import graph


def run(topic: str) -> None:
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    initial_state = {
        "topic": topic,
        "search_results": "",
        "draft_report": "",
        "review_feedback": "",
        "review_decision": "",
        "iteration": 0,
        "max_iterations": 3,
        "final_report": "",
        "human_approved": False,
        "messages": [],
    }

    print(f"\n{'='*60}")
    print(f"  Agentic Market Research System")
    print(f"  Topic: {topic}")
    print(f"{'='*60}")

    # Run until the HITL interrupt point
    for event in graph.stream(initial_state, config, stream_mode="updates"):
        node = list(event.keys())[0] if event else ""
        if node:
            print(f"  [{node.upper()}] done")

    # Show draft for human review
    state = graph.get_state(config)
    draft = state.values.get("draft_report", "")

    print(f"\n{'='*60}")
    print("DRAFT REPORT:")
    print(f"{'='*60}")
    print(draft)
    print(f"{'='*60}")

    # Human-in-the-loop decision
    choice = input("\nApprove and save this report? [y/n]: ").strip().lower()
    approved = choice == "y"

    graph.update_state(config, {"human_approved": approved}, as_node="human_approval")

    for event in graph.stream(None, config, stream_mode="updates"):
        pass

    if approved:
        print("\nDone! Report saved to reports/")
    else:
        print("\nReport discarded.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        topic = input("Enter research topic: ").strip()
    else:
        topic = " ".join(sys.argv[1:])

    if not topic:
        print("Error: please provide a topic.")
        sys.exit(1)

    run(topic)
