import argparse
import asyncio
from dotenv import load_dotenv
from app.analyzer import IncidentAnalyzer


def main() -> None:
    load_dotenv()

    parser = argparse.ArgumentParser(
            description="AI Incident Response Copilot"
    )

    parser.add_argument(
            "incident",
            help="Description of the production incident"
    )

    args = parser.parse_args()
    analyzer = IncidentAnalyzer()

    analysis = asyncio.run(
            analyzer.analyze(args.incident)
    )

    print(analysis.model_dump_json(indent=2))


if __name__ == "__main__":
    main()


