"""
chat.py - talk to the HR policy assistant in the terminal.

  python src/chat.py
  python src/chat.py --demo        # force offline demo mode

Type 'sources' to see the sources of the last answer, 'reset' to clear the history, 'quit' to exit.
"""
import argparse
from rag import RAGPipeline

ap = argparse.ArgumentParser(); ap.add_argument("--demo", action="store_true"); a = ap.parse_args()
bot = RAGPipeline(force_demo=a.demo)
print(f"HR Policy Assistant · mode: {bot.gen.name} · {len(bot.chunks)} chunks from {len({c.doc for c in bot.chunks})} documents")
print("Ask about leave, hybrid work, travel, conduct, IT security, benefits, performance or onboarding.\n")
history, last = [], None
while True:
    try:
        q = input("You: ").strip()
    except (EOFError, KeyboardInterrupt):
        break
    if not q:
        continue
    if q.lower() in ("quit", "exit"):
        break
    if q.lower() == "reset":
        history = []; print("(history cleared)\n"); continue
    if q.lower() == "sources" and last:
        for c in last["citations"]:
            print(f"  [{c['id']}] {c['doc']} > {c['section']}\n     {c['snippet']}...")
        print(); continue
    last = bot.ask(q, history)
    print(f"Bot: {last['answer']}")
    if last["standalone_question"] != q:
        print(f"     (understood as: {last['standalone_question']})")
    print(f"     confidence: {last['confidence']} · sources: {', '.join(c['id'] for c in last['citations']) or 'none'}\n")
    history += [{"role": "user", "content": q}, {"role": "assistant", "content": last["answer"]}]
