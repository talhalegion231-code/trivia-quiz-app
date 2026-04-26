import tkinter as tk
from tkinter import font as tkfont
import html
from question_model import Question
from data import question_data
from quiz_brain import QuizBrain

# ══════════════════════════════════════════════════════════════════════════════
#  THEME
# ══════════════════════════════════════════════════════════════════════════════
BG          = "#0f0f1a"
CARD_BG     = "#1a1a2e"
CARD_BORDER = "#2a2a50"
ACCENT      = "#6c63ff"
ACCENT_DARK = "#4b44cc"
TRUE_CLR    = "#00c896"
TRUE_DARK   = "#009e77"
FALSE_CLR   = "#ff4d6d"
FALSE_DARK  = "#cc2244"
TEXT_MAIN   = "#f0f0ff"
TEXT_DIM    = "#7070aa"
GOLD        = "#ffd166"
CORRECT_BG  = "#0d2e22"
WRONG_BG    = "#2e0d18"
PROGRESS_BG = "#1e1e38"


def rounded_rect(canvas, x1, y1, x2, y2, r, **kwargs):
    """Draw a rounded rectangle on a Canvas widget."""
    pts = [
        x1+r, y1,   x2-r, y1,
        x2,   y1,   x2,   y1+r,
        x2,   y2-r, x2,   y2,
        x2-r, y2,   x1+r, y2,
        x1,   y2,   x1,   y2-r,
        x1,   y1+r, x1,   y1,
        x1+r, y1,
    ]
    return canvas.create_polygon(pts, smooth=True, **kwargs)


# ══════════════════════════════════════════════════════════════════════════════
#  QUIZ UI
# ══════════════════════════════════════════════════════════════════════════════
class QuizUI:
    def __init__(self, root, quiz: QuizBrain):
        self.root = root
        self.quiz = quiz
        self.total = len(quiz.question_list)

        self.root.title("True / False Quiz")
        self.root.geometry("680x560")
        self.root.resizable(False, False)
        self.root.configure(bg=BG)

        # fonts
        self.f_title  = tkfont.Font(family="Helvetica", size=15, weight="bold")
        self.f_score  = tkfont.Font(family="Helvetica", size=11, weight="bold")
        self.f_counter= tkfont.Font(family="Helvetica", size=10)
        self.f_q      = tkfont.Font(family="Helvetica", size=13)
        self.f_btn    = tkfont.Font(family="Helvetica", size=13, weight="bold")
        self.f_fb     = tkfont.Font(family="Helvetica", size=11, weight="bold")
        self.f_big    = tkfont.Font(family="Helvetica", size=28, weight="bold")
        self.f_small  = tkfont.Font(family="Helvetica", size=10)

        self._build_ui()
        self._show_question()

    # ── Build static UI skeleton ───────────────────────────────────────────────
    def _build_ui(self):
        # ── Header bar ────────────────────────────────────────────────────────
        self.header = tk.Canvas(self.root, height=60, bg=CARD_BG,
                                highlightthickness=0)
        self.header.pack(fill="x")

        self.header.create_text(28, 30, text="💻", font=("Helvetica", 20),
                                anchor="w", fill=TEXT_MAIN)
        self.header.create_text(60, 24, text="True / False Quiz",
                                font=self.f_title, anchor="w", fill=TEXT_MAIN)
        self.header.create_text(62, 42, text="Computer Science and Video Games Edition",
                                font=self.f_small, anchor="w", fill=TEXT_DIM)

        self.score_var = tk.StringVar(value="Score  0 / 0")
        self.score_lbl = tk.Label(self.root, textvariable=self.score_var,
                                  bg=CARD_BG, fg=GOLD, font=self.f_score)
        self.score_lbl.place(x=580, y=20, anchor="ne")
        self.root.update_idletasks()

        # ── Progress bar ──────────────────────────────────────────────────────
        self.prog_canvas = tk.Canvas(self.root, height=8, bg=PROGRESS_BG,
                                     highlightthickness=0)
        self.prog_canvas.pack(fill="x")
        self.prog_fill = self.prog_canvas.create_rectangle(
            0, 0, 0, 8, fill=ACCENT, width=0)

        # ── Counter label ─────────────────────────────────────────────────────
        self.counter_lbl = tk.Label(self.root, text="", bg=BG, fg=TEXT_DIM,
                                    font=self.f_counter)
        self.counter_lbl.pack(pady=(18, 6))

        # ── Question card (Canvas for rounded corners) ────────────────────────
        self.card_canvas = tk.Canvas(self.root, width=600, height=150,
                                     bg=BG, highlightthickness=0)
        self.card_canvas.pack()

        self.card_rect = rounded_rect(self.card_canvas, 0, 0, 600, 150, 16,
                                      fill=CARD_BG, outline=CARD_BORDER, width=1)
        self.q_text_id = self.card_canvas.create_text(
            300, 75, text="", width=560, font=self.f_q,
            fill=TEXT_MAIN, justify="center")

        # ── Feedback label ────────────────────────────────────────────────────
        self.feedback_lbl = tk.Label(self.root, text="", bg=BG,
                                     font=self.f_fb, pady=8)
        self.feedback_lbl.pack()

        # ── Answer buttons ────────────────────────────────────────────────────
        btn_row = tk.Frame(self.root, bg=BG)
        btn_row.pack(pady=4)

        self.true_btn = self._make_btn(btn_row, "✔   TRUE",  TRUE_CLR,
                                       TRUE_DARK,  lambda: self._answer("True"))
        self.true_btn.pack(side="left", padx=14)

        self.false_btn = self._make_btn(btn_row, "✘   FALSE", FALSE_CLR,
                                        FALSE_DARK, lambda: self._answer("False"))
        self.false_btn.pack(side="left", padx=14)

        # ── Next / Results button (hidden until answer) ───────────────────────
        self.next_btn = tk.Button(
            self.root, text="Next  →", width=20, height=1,
            bg=ACCENT, fg=TEXT_MAIN, font=self.f_btn,
            relief="flat", bd=0,
            activebackground=ACCENT_DARK, activeforeground=TEXT_MAIN,
            cursor="hand2", command=self._next
        )

    def _make_btn(self, parent, text, color, active_color, cmd):
        return tk.Button(
            parent, text=text, width=13, height=2,
            bg=color, fg="#ffffff", font=self.f_btn,
            relief="flat", bd=0,
            activebackground=active_color, activeforeground="#ffffff",
            cursor="hand2", command=cmd
        )

    # ── Question display ───────────────────────────────────────────────────────
    def _show_question(self):
        q = self.quiz.question_list[self.quiz.question_number]
        num = self.quiz.question_number + 1

        self.card_canvas.itemconfig(self.card_rect,
                                    fill=CARD_BG, outline=CARD_BORDER)
        self.card_canvas.itemconfig(self.q_text_id,
                                    text=html.unescape(q.text), fill=TEXT_MAIN)

        self.counter_lbl.config(
            text=f"Question  {num}  of  {self.total}")
        self.score_var.set(
            f"Score  {self.quiz.score} / {self.quiz.question_number}")
        self.feedback_lbl.config(text="", bg=BG)

        self.true_btn.config(state="normal",  bg=TRUE_CLR)
        self.false_btn.config(state="normal", bg=FALSE_CLR)
        self.next_btn.pack_forget()
        self._update_progress(num)

    # ── Answer handling ────────────────────────────────────────────────────────
    def _answer(self, choice):
        correct = self.quiz.question_list[self.quiz.question_number].answer
        self.quiz.question_number += 1
        is_right = choice.lower() == correct.lower()

        if is_right:
            self.quiz.score += 1
            self.card_canvas.itemconfig(self.card_rect,
                                        fill=CORRECT_BG, outline=TRUE_CLR)
            self.card_canvas.itemconfig(self.q_text_id, fill=TRUE_CLR)
            self.feedback_lbl.config(text="✔  Correct!", fg=TRUE_CLR, bg=BG)
        else:
            self.card_canvas.itemconfig(self.card_rect,
                                        fill=WRONG_BG, outline=FALSE_CLR)
            self.card_canvas.itemconfig(self.q_text_id, fill=FALSE_CLR)
            self.feedback_lbl.config(
                text=f"✘  Wrong — the answer was {correct}",
                fg=FALSE_CLR, bg=BG)

        self.score_var.set(
            f"Score  {self.quiz.score} / {self.quiz.question_number}")
        self.true_btn.config(state="disabled")
        self.false_btn.config(state="disabled")

        is_last = not self.quiz.still_has_question()
        self.next_btn.config(text="See Results ✦" if is_last else "Next  →")
        self.next_btn.pack(pady=10)

    def _next(self):
        if self.quiz.still_has_question():
            self._show_question()
        else:
            self._show_results()

    # ── Progress bar ───────────────────────────────────────────────────────────
    def _update_progress(self, current_num):
        self.prog_canvas.update_idletasks()
        w = self.prog_canvas.winfo_width()
        filled = int(w * current_num / self.total)
        self.prog_canvas.coords(self.prog_fill, 0, 0, filled, 8)

    # ── Results screen ─────────────────────────────────────────────────────────
    def _show_results(self):
        for w in self.root.winfo_children():
            w.destroy()

        pct = round(self.quiz.score / self.total * 100)

        if   pct == 100: title, color = "🏆  Perfect Score!",    GOLD
        elif pct >= 80:  title, color = "🎉  Great Job!",         TRUE_CLR
        elif pct >= 60:  title, color = "👍  Not Bad!",           ACCENT
        else:            title, color = "📚  Keep Practicing!",   FALSE_CLR

        tk.Label(self.root, text="— Quiz Complete —", bg=BG,
                 fg=TEXT_DIM, font=self.f_counter).pack(pady=(44, 4))
        tk.Label(self.root, text=title, bg=BG, fg=color,
                 font=self.f_big).pack(pady=(0, 28))

        # stat cards
        stats_row = tk.Frame(self.root, bg=BG)
        stats_row.pack()
        for label, value, clr in [
            ("Correct",  str(self.quiz.score),              TRUE_CLR),
            ("Wrong",    str(self.total - self.quiz.score), FALSE_CLR),
            ("Accuracy", f"{pct}%",                         GOLD),
        ]:
            c = tk.Canvas(stats_row, width=150, height=100,
                          bg=BG, highlightthickness=0)
            c.pack(side="left", padx=10)
            rounded_rect(c, 0, 0, 150, 100, 12,
                         fill=CARD_BG, outline=CARD_BORDER, width=1)
            c.create_text(75, 42, text=value,
                          font=self.f_big, fill=clr)
            c.create_text(75, 76, text=label,
                          font=self.f_small, fill=TEXT_DIM)

        tk.Label(self.root,
                 text=f"You scored  {self.quiz.score}  out of  {self.total}",
                 bg=BG, fg=TEXT_MAIN,
                 font=self.f_score).pack(pady=(28, 6))

        tk.Button(self.root, text="▶  Play Again", width=20, height=2,
                  bg=ACCENT, fg=TEXT_MAIN, font=self.f_btn,
                  relief="flat", bd=0,
                  activebackground=ACCENT_DARK, activeforeground=TEXT_MAIN,
                  cursor="hand2", command=self._restart).pack(pady=14)

    # ── Restart ────────────────────────────────────────────────────────────────
    def _restart(self):
        question_bank = [Question(q["question"], q["correct_answer"])
                         for q in question_data]
        self.quiz  = QuizBrain(question_bank)
        self.total = len(question_bank)
        for w in self.root.winfo_children():
            w.destroy()
        self._build_ui()
        self._show_question()


# ══════════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    question_bank = [Question(q["question"], q["correct_answer"])
                     for q in question_data]
    quiz = QuizBrain(question_bank)

    root = tk.Tk()
    app  = QuizUI(root, quiz)
    root.mainloop()