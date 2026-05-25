from app.infrastructure.db.base import SessionLocal
from app.infrastructure.db.repositories import SqlRagContextRepo
from app.domain.models import RagContext


SEED_CONTEXT = [
    ("priority", "Prioritize enterprise AI, data platforms, cybersecurity, Microsoft ecosystem, and automation."),
    ("competitor", "Monitor Microsoft, Google, OpenAI, Anthropic, AWS, Salesforce, ServiceNow, and Databricks."),
    ("topic", "Prefer news with clear business impact for enterprise technology leaders."),
    ("blocked", "Generic startup funding with no enterprise product or customer signal."),
    ("style", "Use concise executive language. Avoid hype and speculative claims."),
    ("allowed_source", "TechCrunch"),
    ("allowed_source", "The Verge"),
]


def main() -> None:
    session = SessionLocal()
    try:
        repo = SqlRagContextRepo(session)
        for kind, text in SEED_CONTEXT:
            repo.save(RagContext(kind=kind, text=text))
    finally:
        session.close()


if __name__ == "__main__":
    main()
