from dotenv import load_dotenv
from rag_chain import build_chain

load_dotenv()

def main():
    print("\n\n==========:[ Telecom Customer Care ChatBot ]:==========")
    print("Ask question and press Enter.\nType 'quit', 'exit', 'Q' to close\n")

    chain = build_chain()

    while True:
        question = input("Ask question: ").strip()
        if question.lower() in ("quit", "exit", "Q"):
            print("Goodbye!")
            return
        
        print("\nAssistant: ")
        for chunk in chain.stream(question):
            print(chunk, end="", flush=True)
        print("\n")


if __name__ == "__main__":
    main()
