"""Entrypoint: python run.py"""
import uvicorn
from src.config import get_settings

def main():
    settings = get_settings()
    print(f"""
+==================================================+
|         Agentic AI Data System v0.1.0            |
|                                                  |
|  LLM:   {settings.llm_provider:<20s}            |
|  Port:  {settings.port:<20d}            |
+==================================================+
""")
    uvicorn.run(
        "src.main:app",
        host=settings.host,
        port=settings.port,
        reload=True,
        log_level="info",
    )

if __name__ == "__main__":
    main()
