"""Terminal demo (backup for the video):  python demo/cli.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agent.core import handle

def show(r):
    if r["type"] == "clarify":
        print("\n🤖 " + r["question"]); return
    print("\nAssumptions:" if r["assumptions"] else "")
    for a in r["assumptions"]: print("  •", a)
    for i, x in enumerate(r["items"], 1):
        print(f"\n{i}. {x['name']}  ₹{x['price']:,}\n   why: {x['why']}")

if __name__ == "__main__":
    while True:
        q = input("\nYou: ").strip()
        if not q: break
        r = handle(q); show(r)
        if r["type"] == "clarify":
            show(handle(q + ". " + input("You: "), allow_clarify=False))
