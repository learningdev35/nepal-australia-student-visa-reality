import argparse
from .ingest import load_registry, ingest, extract_pdf_report
from .validate import validate

def main():
    parser = argparse.ArgumentParser(prog="visa-research")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list-sources")
    p_ingest = sub.add_parser("ingest")
    p_ingest.add_argument("--source", required=True)
    p_pdf = sub.add_parser("ingest-pdf")\n    p_pdf.add_argument("--source", required=True)\n    sub.add_parser("validate")
    args = parser.parse_args()

    if args.command == "list-sources":
        for key, value in load_registry().get("sources", {}).items():
            print(f"{key}: enabled={value.get('enabled')} | {value.get('title')}")
    elif args.command == "ingest":
        output, manifest = ingest(args.source)
        print(f"Created {output}")
        print(f"Created {manifest}")
    elif args.command == "ingest-pdf":\n        output, manifest = extract_pdf_report(args.source)\n        print(f"Extracted page-labelled text to {output}")\n        print(f"Created manifest {manifest}")\n    elif args.command == "validate":
        errors = validate()
        if errors:
            for error in errors:
                print(f"ERROR: {error}")
            raise SystemExit(1)
        print("Validation passed.")

if __name__ == "__main__":
    main()
