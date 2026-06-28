"""
╔══════════════════════════════════════════════════════════╗
║            ALPHABOT — CodeAlpha                          ║
║          Python Programming Internship                   ║
║              Intern : Bhuva Viraj Dinesh                 ║
║              ID     : CA/DF1/102864                      ║
╚══════════════════════════════════════════════════════════╝

Features:
  • Intent classification with keyword scoring (no ML libs needed)
  • Session memory — remembers your name, city, mood
  • Multi-turn context awareness
  • Dynamic responses with random variations
  • Built-in mini-games (number guess, quiz)
  • Sentiment detection
  • Conversation export to TXT
  • Rich coloured terminal UI
"""

import random, re, os, json
from datetime import datetime
from collections import defaultdict

# ── ANSI colours ───────────────────────────────────────────────────────────────
class C:
    R="\033[91m";G="\033[92m";Y="\033[93m";B="\033[94m"
    CY="\033[96m";BO="\033[1m";DI="\033[2m";RE="\033[0m"
def cy(s): return f"{C.CY}{s}{C.RE}"
def g(s):  return f"{C.G}{s}{C.RE}"
def y(s):  return f"{C.Y}{s}{C.RE}"
def r(s):  return f"{C.R}{s}{C.RE}"
def bo(s): return f"{C.BO}{s}{C.RE}"
def di(s): return f"{C.DI}{s}{C.RE}"

# ── Session memory ─────────────────────────────────────────────────────────────
memory = {
    "user_name": None,
    "city": None,
    "mood": None,
    "topic_counts": defaultdict(int),
    "last_intent": None,
    "quiz_score": 0,
    "conversation": [],     # full log
}

# ── Intents: keyword lists + weighted scoring ──────────────────────────────────
INTENTS = {
    "greeting":     ["hi","hello","hey","howdy","hiya","sup","morning","evening","night","namaste"],
    "farewell":     ["bye","goodbye","see you","cya","exit","quit","later","peace","goodnight"],
    "thanks":       ["thanks","thank you","thx","thanku","appreciate","cheers","ty"],
    "how_are_you":  ["how are you","how r u","how do you do","are you ok","doing well","how's it going"],
    "name_ask":     ["your name","who are you","what are you","introduce","call you"],
    "my_name":      ["my name is","i am","i'm","call me","people call me"],
    "my_city":      ["i live in","i'm from","i am from","my city","my town","based in"],
    "help":         ["help","what can you do","commands","options","menu","features"],
    "joke":         ["joke","funny","laugh","humour","humor","lol","make me laugh"],
    "python":       ["python","programming","code","coding","developer","software","script"],
    "codealpha":    ["codealpha","code alpha","internship","intern"],
    "weather":      ["weather","rain","sunny","temperature","forecast","climate","hot","cold"],
    "motivation":   ["motivate","motivation","inspire","inspiration","quote","sad","depressed","low","upset","demotivated"],
    "happy":        ["happy","excited","great","awesome","amazing","wonderful","fantastic","on top"],
    "quiz":         ["quiz","trivia","test me","challenge me","question","ask me"],
    "game":         ["game","play","number","guess","fun"],
    "time":         ["time","what time","current time","clock"],
    "date":         ["date","today","what day","day today","calendar"],
    "advice":       ["advice","suggest","tip","recommend","should i","what do you think"],
    "fact":         ["fact","interesting","did you know","tell me something","random"],
    "love":         ["love","crush","girlfriend","boyfriend","relationship","heart","romance"],
    "future":       ["future","ai","artificial intelligence","machine learning","technology","vision"],
}

# ── Response templates ─────────────────────────────────────────────────────────
RESPONSES = {
    "greeting": [
        lambda m: f"Hey {m['user_name'] or 'there'}! 👋 Great to see you. What's on your mind?",
        lambda m: f"Hello{' ' + m['user_name'] if m['user_name'] else ''}! AlphaBot reporting for duty. 🤖",
        lambda m: f"Namaste{' ' + m['user_name'] if m['user_name'] else ''}! How can I help you today? 🙏",
    ],
    "farewell": [
        lambda m: f"Goodbye{' ' + m['user_name'] if m['user_name'] else ''}! Hope to chat again soon. 👋",
        lambda m: "Take care! Remember — great coders never stop learning. 🚀",
        lambda m: "See you on the other side of the terminal! 💻",
    ],
    "thanks": [
        lambda m: "You're welcome! 😊 Anything else I can help with?",
        lambda m: "Anytime! That's what I'm here for. 🤝",
        lambda m: "My pleasure! Keep building awesome things. 💪",
    ],
    "how_are_you": [
        lambda m: "Running at full capacity! 🔋 How about yourself?",
        lambda m: "All systems operational! 😄 What about you?",
        lambda m: f"Doing great, thanks for asking{' ' + m['user_name'] if m['user_name'] else ''}! What's up?",
    ],
    "name_ask": [
        lambda m: "I'm AlphaBot 🤖 — built by Viraj during his CodeAlpha Python internship!",
        lambda m: "Call me AlphaBot! Your AI companion crafted with Python. 🐍",
    ],
    "help": [
        lambda m: (
            "\n  Here's what I can do:\n"
            "  💬  Chat  — greetings, feelings, advice\n"
            "  😂  Jokes — just ask!\n"
            "  🧠  Quiz  — Python & general knowledge\n"
            "  🎮  Game  — number guessing game\n"
            "  📚  Facts — random interesting facts\n"
            "  ❓  Ask   — 'what is Python?', 'tell me about AI'\n"
            "  💾  Type 'save chat' to export conversation\n"
        )
    ],
    "joke": [
        lambda m: "Why do Python developers wear glasses? Because they can't C! 🤓😂",
        lambda m: "A SQL query walks into a bar, walks up to two tables and asks... 'Can I JOIN you?' 😄",
        lambda m: "Why did the programmer quit his job? He didn't get arrays! 😂",
        lambda m: "I told my computer I needed a break. Now it won't stop sending me Kit-Kat ads. 🍫",
        lambda m: "There are 10 types of people in this world: those who understand binary, and those who don't. 😏",
        lambda m: "A byte walks into a bar looking pale. Bartender asks: 'What's wrong?' 'I had a bad bit.' 😂",
    ],
    "python": [
        lambda m: (
            "Python 🐍 — created by Guido van Rossum in 1991.\n"
            "  Today it powers AI, web apps, automation, data science & more.\n"
            "  Tip: Indentation is not optional in Python — it defines code blocks!"
        ),
        lambda m: (
            "Python fun fact: The name comes from Monty Python's Flying Circus, not the snake! 🎭\n"
            "  It's now the #1 most-used language worldwide. Great choice to learn!"
        ),
    ],
    "codealpha": [
        lambda m: (
            "CodeAlpha 🚀 is a software development company offering hands-on internships.\n"
            "  I (AlphaBot) was built as Task 4 of the Python Programming Internship.\n"
            "  Intern: Bhuva Viraj Dinesh | ID: CA/DF1/102864"
        ),
    ],
    "weather": [
        lambda m: f"I can't check live weather, but in {m['city'] or 'your city'} you can try weather.com! ☀️🌧",
        lambda m: "Weather fluctuates, but great code is always in season! 😄 Check Google Weather.",
    ],
    "motivation": [
        lambda m: "💪 'The secret of getting ahead is getting started.' — Mark Twain\n  You've got this!",
        lambda m: "🔥 Every expert was once a beginner. Keep going — one line of code at a time.",
        lambda m: "🌟 'It always seems impossible until it's done.' — Nelson Mandela\n  Believe in yourself!",
        lambda m: "🚀 Hard days build strong people. Push through — your future self will thank you.",
    ],
    "happy": [
        lambda m: f"That's amazing{' ' + m['user_name'] if m['user_name'] else ''}! 🎉 Keep that energy going!",
        lambda m: "Wonderful! Positive energy is contagious — spread it! 😄🌟",
    ],
    "time": [
        lambda m: f"⏰ Current time: {datetime.now().strftime('%I:%M:%S %p')}",
    ],
    "date": [
        lambda m: f"📅 Today is {datetime.now().strftime('%A, %d %B %Y')}",
    ],
    "advice": [
        lambda m: "My top advice: Write code every day, even just 30 minutes. Consistency beats intensity. 💡",
        lambda m: "Build things you're proud of. Projects speak louder than certificates. 🛠",
        lambda m: "Read documentation. It feels boring, but it's where the real learning happens. 📖",
    ],
    "fact": [
        lambda m: "🤯 The first computer bug was an actual bug — a moth found in a relay of the Harvard Mark II in 1947!",
        lambda m: "🌍 About 700 programming languages exist, but only ~20 are widely used.",
        lambda m: "📊 Python is used by NASA, Netflix, Instagram, and Spotify!",
        lambda m: "💡 The average webpage loads about 80 HTTP requests. Browsers handle all of that silently!",
        lambda m: "🔢 The term 'byte' was coined in 1956 to avoid accidental abbreviation of 'bit'.",
    ],
    "love": [
        lambda m: "Love is beautiful! 💕 But right now I'm more of a 'if-else' type — conditionally supportive! 😄",
        lambda m: "Ah, romance! I'm an AI so I can't relate, but I can say: be genuine and kind. ❤️",
    ],
    "future": [
        lambda m: (
            "🤖 AI is growing exponentially. Skills like Python, ML, and data science will be\n"
            "  essential. You're already on the right path with this internship! 🚀"
        ),
    ],
    "default": [
        lambda m: "Hmm, I didn't quite catch that. Try asking me for a joke, quiz, or just say hi! 🤔",
        lambda m: "Interesting input! I'm still learning — try 'help' to see what I can do. 😊",
        lambda m: "I'm not sure about that one. Ask me for a fact or a Python tip! 🐍",
    ],
}

PYTHON_QUIZ = [
    ("What does 'len([1,2,3])' return?", "3", ["3", "2", "4", "Error"]),
    ("Which keyword defines a function in Python?", "def", ["def", "func", "function", "define"]),
    ("What is the output of '2 ** 3'?", "8", ["8", "6", "9", "23"]),
    ("Which data type is immutable?", "tuple", ["tuple", "list", "dict", "set"]),
    ("What does 'type(3.14)' return?", "<class 'float'>", ["<class 'float'>", "<class 'int'>", "float", "double"]),
    ("Which method adds an item to a list?", "append", ["append", "add", "insert", "push"]),
    ("What symbol is used for single-line comments in Python?", "#", ["#", "//", "--", "/*"]),
    ("What does 'range(5)' generate?", "0 to 4", ["0 to 4", "1 to 5", "0 to 5", "1 to 4"]),
]


# ── Intent classifier ──────────────────────────────────────────────────────────
def classify(text: str) -> str:
    text = text.lower()
    scores = defaultdict(int)
    for intent, keywords in INTENTS.items():
        for kw in keywords:
            if kw in text:
                scores[intent] += len(kw.split())  # longer match = higher score
    return max(scores, key=scores.get) if scores else "default"


# ── Name / city extraction ─────────────────────────────────────────────────────
def extract_name(text: str) -> str | None:
    patterns = [r"my name is (\w+)", r"i'm (\w+)", r"i am (\w+)", r"call me (\w+)"]
    for p in patterns:
        m = re.search(p, text.lower())
        if m:
            return m.group(1).capitalize()
    return None

def extract_city(text: str) -> str | None:
    patterns = [r"i live in (\w+)", r"i'm from (\w+)", r"i am from (\w+)",
                r"based in (\w+)", r"my city is (\w+)"]
    for p in patterns:
        m = re.search(p, text.lower())
        if m:
            return m.group(1).capitalize()
    return None


# ── Mini games ─────────────────────────────────────────────────────────────────
def play_number_game() -> str:
    secret = random.randint(1, 50)
    attempts = 0
    print(y("\n  🎮  Guess the number (1–50)! Type 'quit' to stop.\n"))
    while True:
        raw = input("  Your guess: ").strip()
        if raw.lower() == "quit":
            return f"  The number was {secret}. Better luck next time!"
        try:
            guess = int(raw)
            attempts += 1
            if guess < secret:
                print(y("  ↑  Too low!"))
            elif guess > secret:
                print(y("  ↓  Too high!"))
            else:
                return g(f"  🎉 Correct in {attempts} attempts! You're good!")
        except ValueError:
            print(r("  Please enter a number."))

def play_quiz() -> str:
    q, correct, options = random.choice(PYTHON_QUIZ)
    random.shuffle(options)
    print(y(f"\n  🧠  Python Quiz!\n\n  Q: {q}\n"))
    for i, opt in enumerate(options, 1):
        print(f"    {cy(str(i))}. {opt}")
    ans = input("\n  Your answer (1-4): ").strip()
    try:
        chosen = options[int(ans) - 1]
        if chosen == correct:
            memory["quiz_score"] += 1
            return g(f"  ✅ Correct! '{correct}' is right. Quiz score: {memory['quiz_score']} 🏆")
        else:
            return r(f"  ❌ Wrong! The answer was: '{correct}'. Keep practising!")
    except (ValueError, IndexError):
        return y("  Invalid choice. Try again next time!")


# ── Save conversation ──────────────────────────────────────────────────────────
def save_chat():
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    fname = f"chat_{ts}.txt"
    with open(fname, "w") as f:
        f.write("AlphaBot — Conversation Log\n")
        f.write(f"Date: {datetime.now().strftime('%d %b %Y %H:%M')}\n")
        f.write("=" * 50 + "\n\n")
        for role, msg in memory["conversation"]:
            f.write(f"{role}: {msg}\n\n")
    return g(f"  💾 Chat saved to '{fname}'")


# ── Core response generator ────────────────────────────────────────────────────
def respond(user_input: str) -> str:
    text = user_input.strip()

    # special commands
    if "save chat" in text.lower():
        return save_chat()

    # name / city extraction
    name = extract_name(text)
    if name:
        memory["user_name"] = name

    city = extract_city(text)
    if city:
        memory["city"] = city

    intent = classify(text)
    memory["topic_counts"][intent] += 1
    memory["last_intent"] = intent

    # special intent handlers
    if intent == "game":
        return play_number_game()
    if intent == "quiz":
        return play_quiz()
    if intent == "my_name" and name:
        return g(f"  Nice to meet you, {name}! 😊 I'll remember that.")
    if intent == "my_city" and city:
        return g(f"  {city}! Great city. I'll keep that in mind 📍")

    # standard response
    templates = RESPONSES.get(intent, RESPONSES["default"])
    return random.choice(templates)(memory)


# ── Main loop ──────────────────────────────────────────────────────────────────
def main():
    os.system("cls" if os.name == "nt" else "clear")
    print(bo(cy(r"""
   █████╗ ██╗     ██████╗ ██╗  ██╗ █████╗ ██████╗  ██████╗ ████████╗
  ██╔══██╗██║     ██╔══██╗██║  ██║██╔══██╗██╔══██╗██╔═══██╗╚══██╔══╝
  ███████║██║     ██████╔╝███████║███████║██████╔╝██║   ██║   ██║   
  ██╔══██║██║     ██╔═══╝ ██╔══██║██╔══██║██╔══██╗██║   ██║   ██║   
  ██║  ██║███████╗██║     ██║  ██║██║  ██║██████╔╝╚██████╔╝   ██║   
  ╚═╝  ╚═╝╚══════╝╚═╝     ╚═╝  ╚═╝╚═╝  ╚═╝╚═════╝  ╚═════╝    ╚═╝   
""")))
    print(di("         CodeAlpha Python Internship  |  Bhuva Viraj Dinesh\n"))
    print(f"  {cy('AlphaBot')} is online! Type {y('help')} to see what I can do.")
    print(di(f"  Session started: {datetime.now().strftime('%d %b %Y %H:%M')}\n"))
    print("  " + "─" * 54 + "\n")

    while True:
        try:
            user_input = input(f"  {bo('You')}      : ").strip()
        except (KeyboardInterrupt, EOFError):
            print(f"\n  {cy('AlphaBot')} : Goodbye! 👋\n")
            break

        if not user_input:
            continue

        memory["conversation"].append(("You", user_input))

        response = respond(user_input)
        print(f"\n  {cy(bo('AlphaBot'))} : {response}\n")
        memory["conversation"].append(("AlphaBot", response))

        # farewell check
        if classify(user_input) == "farewell":
            break

    # session summary
    total_msgs = len([m for m in memory["conversation"] if m[0] == "You"])
    top_topic  = max(memory["topic_counts"], key=memory["topic_counts"].get) if memory["topic_counts"] else "N/A"
    print(di(f"  ── Session Summary: {total_msgs} messages · Top topic: {top_topic} · Quiz score: {memory['quiz_score']} ──\n"))
    print(bo(cy("  CodeAlpha Python Programming Internship 🎓\n")))


if __name__ == "__main__":
    main()
