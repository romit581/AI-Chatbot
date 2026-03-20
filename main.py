import tkinter as tk
from tkinter import scrolledtext
from openai import OpenAI

# 🔑 Setup OpenRouter
client = OpenAI(
    api_key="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",
    base_url="https://openrouter.ai/api/v1"
)

# Store conversation
messages = [
    {"role": "system", "content": "You are a helpful AI assistant."}
]

# Function to send message
def send_message():
    user_input = entry.get()

    if user_input.strip() == "":
        return

    # Show user message
    chat_area.insert(tk.END, "You: " + user_input + "\n", "user")
    entry.delete(0, tk.END)

    messages.append({"role": "user", "content": user_input})

    try:
        response = client.chat.completions.create(
            model="deepseek/deepseek-chat",
            messages=messages
        )

        reply = response.choices[0].message.content
        messages.append({"role": "assistant", "content": reply})

        # Show bot response
        chat_area.insert(tk.END, "Bot: " + reply + "\n\n", "bot")

    except Exception as e:
        chat_area.insert(tk.END, "Error: " + str(e) + "\n\n")

    chat_area.yview(tk.END)


# ---------------- UI ---------------- #

root = tk.Tk()
root.title("AI Chat App")
root.geometry("500x600")

# Chat display
chat_area = scrolledtext.ScrolledText(root, wrap=tk.WORD, font=("Arial", 12))
chat_area.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

# Colors
chat_area.tag_config("user", foreground="blue")
chat_area.tag_config("bot", foreground="green")

# Input frame
frame = tk.Frame(root)
frame.pack(pady=10)

entry = tk.Entry(frame, width=35, font=("Arial", 12))
entry.pack(side=tk.LEFT, padx=5)

send_button = tk.Button(frame, text="Send", command=send_message)
send_button.pack(side=tk.LEFT)

# Enter key support
root.bind("<Return>", lambda event: send_message())

root.mainloop()