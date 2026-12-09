"""Interactive chat in the terminal. Run: python -m chatbot.chat"""
from .engine import Session, handle

# Free chat for trying the bot. Run: python -m chatbot.chat  (type خروج or exit to quit)
def chat_loop():
    chat_session = Session()
    print("=" * 50, "\nمساعد خدمة العملاء السوداني. اكتبي خروج لإنهاء المحادثة\n" + "=" * 50)
    while True:
        message = input("\nأنتِ: ").strip()
        if message.lower() in ("خروج", "exit", "quit"):
            print("انتهت المحادثة."); break
        if message:
            res = handle(chat_session, message)
            print("\nالمساعد:\n" + res["reply"])
            print("\n[" + res["route"] + " | موضوع جديد: " + str(res["trace"]["plan"]["new_topic"]) + "]")

if __name__ == "__main__":
    chat_loop()
