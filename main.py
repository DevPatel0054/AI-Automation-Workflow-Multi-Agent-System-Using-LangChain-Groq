# main.py

from ai_automation.workflow import run_workflow


def main():
    input_path = "data/papers.json"
    output_path = "data/output.json"

    result = run_workflow(input_path, output_path)

    # Pretty-print a quick summary to terminal
    print("\n=== AI Automation Result Summary ===")
    print(f"Total papers: {result['num_papers']}")
    for topic in result["topics"]:
        print(f"- Topic: {topic['topic']} (papers: {topic['num_papers']})")
    print("Full JSON saved to:", output_path)


if __name__ == "__main__":
    main()
