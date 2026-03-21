import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QScrollArea
)
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation
from PyQt5.QtGui import QFont, QPixmap
from openai import OpenAI

# 🔑 OpenRouter setup
client = OpenAI(
    api_key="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",
    base_url="https://openrouter.ai/api/v1",
    default_headers={
        "HTTP-Referer": "http://localhost",
        "X-Title": "AI Chat App"
    }
)

messages = [
    {"role": "system", "content": "You are a helpful AI assistant."}
]

# ---------------- MESSAGE BUBBLE ---------------- #

class MessageBubble(QWidget):
    def __init__(self, text, is_user=False):
        super().__init__()

        self.setStyleSheet("background: transparent;")

        layout = QHBoxLayout()
        layout.setContentsMargins(10, 5, 10, 5)

        # Avatar Image
        avatar = QLabel()
        pixmap = QPixmap("assets/user.png" if is_user else "assets/bot.png")
        avatar.setPixmap(pixmap.scaled(32, 32, Qt.KeepAspectRatio, Qt.SmoothTransformation))

        # Bubble
        bubble = QLabel(text)
        bubble.setWordWrap(True)
        bubble.setMaximumWidth(320)
        bubble.setFont(QFont("Segoe UI", 10))

        if is_user:
            bubble.setStyleSheet("""
                background-color: #4FC3F7;
                color: black;
                padding: 10px;
                border-radius: 18px;
            """)
            layout.addStretch()
            layout.addWidget(bubble)
            layout.addWidget(avatar)
        else:
            bubble.setStyleSheet("""
                background-color: #2A2A2A;
                color: white;
                padding: 10px;
                border-radius: 18px;
            """)
            layout.addWidget(avatar)
            layout.addWidget(bubble)
            layout.addStretch()

        self.setLayout(layout)

        # ✨ Fade animation
        self.setWindowOpacity(0)
        self.anim = QPropertyAnimation(self, b"windowOpacity")
        self.anim.setDuration(400)
        self.anim.setStartValue(0)
        self.anim.setEndValue(1)
        self.anim.start()


# ---------------- MAIN APP ---------------- #

class ChatApp(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("AI Chat")
        self.setGeometry(100, 100, 520, 680)

        self.setStyleSheet("""
            QWidget {
                background-color: #0f0f0f;
                color: white;
            }
        """)

        main_layout = QVBoxLayout()

        # Header
        header = QLabel("AI Chat")
        header.setAlignment(Qt.AlignCenter)
        header.setStyleSheet("""
            background-color: #202123;
            font-size: 16px;
            font-weight: bold;
            padding: 12px;
        """)

        # Chat Layout
        self.chat_layout = QVBoxLayout()
        self.chat_layout.setAlignment(Qt.AlignTop)

        chat_widget = QWidget()
        chat_widget.setLayout(self.chat_layout)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setWidget(chat_widget)
        self.scroll.setStyleSheet("border: none;")

        # Input Area
        input_layout = QHBoxLayout()

        self.input = QLineEdit()
        self.input.setPlaceholderText("Message AI...")
        self.input.setStyleSheet("""
            background-color: #2A2A2A;
            border-radius: 15px;
            padding: 10px;
        """)

        send_btn = QPushButton("➤")
        send_btn.setStyleSheet("""
            background-color: #19c37d;
            border-radius: 15px;
            padding: 10px;
        """)

        send_btn.clicked.connect(self.send_message)
        self.input.returnPressed.connect(self.send_message)

        input_layout.addWidget(self.input)
        input_layout.addWidget(send_btn)

        # Assemble Layout
        main_layout.addWidget(header)
        main_layout.addWidget(self.scroll)
        main_layout.addLayout(input_layout)

        self.setLayout(main_layout)

        self.add_message("Hi! How can I help you today?", False)

    # ---------------- FUNCTIONS ---------------- #

    def add_message(self, text, is_user):
        bubble = MessageBubble(text, is_user)
        self.chat_layout.addWidget(bubble)

        QTimer.singleShot(100, lambda: self.scroll.verticalScrollBar().setValue(
            self.scroll.verticalScrollBar().maximum()
        ))

    def send_message(self):
        user_text = self.input.text().strip()
        if not user_text:
            return

        self.add_message(user_text, True)
        self.input.clear()

        # Typing indicator
        self.typing = MessageBubble("Typing...", False)
        self.chat_layout.addWidget(self.typing)

        QTimer.singleShot(1000, lambda: self.get_ai_response(user_text))

    def get_ai_response(self, prompt):
        self.typing.setParent(None)

        messages.append({"role": "user", "content": prompt})

        try:
            response = client.chat.completions.create(
                model="openai/gpt-3.5-turbo",
                messages=messages
            )
            reply = response.choices[0].message.content
        except Exception as e:
            print("ERROR:", e)
            reply = "Connection error"

        messages.append({"role": "assistant", "content": reply})

        self.add_message(reply, False)


# ---------------- RUN ---------------- #

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ChatApp()
    window.show()
    sys.exit(app.exec_())